"""Offline tests for local key loading, redaction and provider routing."""

import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from . import api_test as runner
else:
    import api_test as runner


class CredentialTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.env = root / ".env"
        self.env.write_text("OPPER_API_KEY=test-opper\nPUBLICAI_API_KEY=test-public\n")
        for change in (
            patch.dict(os.environ, {}, clear=True),
            patch.object(runner, "ENV_FILE", self.env),
            patch.object(runner, "OUT", root / "results"),
            patch.object(
                runner, "build_opener", side_effect=AssertionError("Unexpected network request")
            ),
        ):
            change.start()
            self.addCleanup(change.stop)

    def test_environment_overrides_file_per_key(self):
        self.env.write_text(
            "export OPPER_API_KEY='from-file'\nPUBLICAI_API_KEY = \"quoted#value=\" # comment\n"
        )
        os.environ["OPPER_API_KEY"] = "from-shell"
        self.assertEqual(runner.read_keys(), {"Opper": "from-shell", "Public AI": "quoted#value="})

    def test_check_is_offline_and_hides_values(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["api_test.py", "check-keys"]), redirect_stdout(output):
            runner.main()
        self.assertEqual(output.getvalue().count("via .env"), 2)
        self.assertNotIn("test-opper", output.getvalue())
        self.assertNotIn("test-public", output.getvalue())
        self.assertFalse(runner.OUT.exists())

    def test_missing_values_do_not_prompt_during_check(self):
        self.env.unlink()
        with patch.object(runner.getpass, "getpass") as prompt, redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                runner.read_keys(check_only=True)
            prompt.assert_not_called()

    def test_invalid_or_swapped_keys_are_rejected_without_echo(self):
        for entry in (
            "OPPER_API_KEY='test-secret",
            "OPPER_API_KEY=zpka_test-secret",
            "test-secret",
        ):
            self.env.write_text(entry + "\nPUBLICAI_API_KEY=test-public\n")
            with self.subTest(entry=entry), self.assertRaises(SystemExit) as error:
                runner.read_keys()
            self.assertNotIn("test-secret", str(error.exception))

    def test_guided_pilot_uses_correct_keys_and_keeps_results_clean(self):
        seen = []

        def fake_request(url, payload, key):
            provider = "Public AI" if url.startswith("https://api.publicai.co/") else "Opper"
            self.assertEqual(url, runner.GATES[provider][0])
            self.assertEqual(key, {"Opper": "test-opper", "Public AI": "test-public"}[provider])
            seen.append((payload["model"], provider))
            return (
                {
                    "choices": [{"message": {"content": "sample"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 2},
                },
                payload["model"],
                100,
            )

        output = io.StringIO()
        with (
            patch.object(runner, "catalog"),
            patch.object(runner, "read_json", fake_request),
            patch.object(runner.time, "sleep"),
            patch.object(sys.stdin, "isatty", return_value=True),
            patch.object(
                runner.getpass, "getpass", side_effect=AssertionError("Unexpected prompt")
            ),
            patch("builtins.input", side_effect=["YES", ""]),
            redirect_stdout(output),
            patch.object(sys, "argv", ["api_test.py", "guided", "--send"]),
            self.assertRaises(SystemExit) as stop,
        ):
            runner.main()
        self.assertEqual(stop.exception.code, 0)
        self.assertCountEqual(seen, [(m["id"], m["gateway"]) for m in runner.METERED])
        logs = output.getvalue() + "".join(p.read_text() for p in runner.OUT.iterdir())
        self.assertNotIn("test-opper", logs)
        self.assertNotIn("test-public", logs)
        self.assertFalse((runner.OUT / ".running.lock").exists())

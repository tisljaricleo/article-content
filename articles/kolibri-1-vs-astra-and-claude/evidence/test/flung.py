"""Use the official FLUNG Space anonymously without billing credentials."""

import json
import re
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener

MODEL = "black-forest-labs/flung-8b"
HOST = "https://black-forest-labs-flung-8b.hf.space/gradio_api"
SETTINGS = dict(
    steps=64,
    stable_stop=4,
    temperature=0.3,
    top_p=0.9,
    max_new_tokens=1024,
    seed=1973,
    randomize_seed=False,
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _open(url, data=None):
    headers = {"User-Agent": "EU-LLM-pilot/1.0"}
    if data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    return build_opener(NoRedirect).open(Request(url, data=data, headers=headers), timeout=120)


def check(model):
    with _open("https://huggingface.co/api/spaces/" + MODEL) as resp:
        info = json.load(resp)
    if (
        model["id"] != MODEL
        or model["api"] != HOST + "/call/chat"
        or info["sha"] != model["space_revision"]
        or info["host"] + "/gradio_api" != HOST
        or MODEL not in info["models"]
    ):
        raise ValueError("The FLUNG endpoint or model revision has changed.")
    with _open(HOST + "/info") as resp:
        schema = json.load(resp)["named_endpoints"]["/chat"]
    if [p["parameter_name"] for p in schema["parameters"]] != ["message", *SETTINGS]:
        raise ValueError("The FLUNG API parameters have changed.")


def result(stream):
    # Earlier events contain partial blocks. Read only the final response.
    event = ""
    for line in stream:
        if line.startswith(b"event:"):
            event = line[6:].strip().decode()
            if event == "error":
                raise ValueError(
                    "The Space stopped the request. Check the daily quota and availability."
                )
        elif event == "complete" and line.startswith(b"data:"):
            chat, _, stats = json.loads(line[5:])
            if chat[-1]["role"] != "assistant":
                raise ValueError("The model response is missing.")
            chunks = chat[-1]["content"]
            text = (
                chunks
                if isinstance(chunks, str)
                else "".join(x["text"] for x in chunks if x.get("type") == "text")
            )
            tokens = re.search(r"<b>(\d+)</b> tokens", stats)
            seconds = re.search(r"<b>([\d.]+)</b> s</span>", stats)
            if tokens is None:
                raise ValueError("The output token count is missing.")
            n = int(tokens.group(1))
            status = (
                "LIMIT"
                if n >= SETTINGS["max_new_tokens"]
                else ("OK" if text.strip() else "NO RESPONSE")
            )
            return dict(
                answer=text,
                status=status,
                served=MODEL,
                inp=None,
                out=n,
                usd=0,
                finish="length" if status == "LIMIT" else "stop",
                provider_seconds=float(seconds.group(1)) if seconds else None,
            )
    raise ValueError("The FLUNG response stream ended early.")


def generate(model, prompt):
    url = HOST + "/call/chat"
    start = time.perf_counter()
    with _open(url, {"data": [prompt, *SETTINGS.values()]}) as response:
        event = json.load(response)["event_id"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", event):
        raise ValueError("Invalid request ID.")
    with _open(url + "/" + event) as stream:
        reply = result(stream)
    reply.update(
        ms=round(1000 * (time.perf_counter() - start)),
        settings=SETTINGS,
        space_revision=model["space_revision"],
    )
    return reply

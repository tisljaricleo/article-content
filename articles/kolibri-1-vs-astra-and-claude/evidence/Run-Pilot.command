#!/bin/zsh -f
cd -- "${0:A:h}" || exit 1
umask 077
/usr/bin/python3 -EsB test/api_test.py guided --send
exit_code=$?
if (( exit_code != 0 )); then
    print "The runner stopped early. Check the message above before restarting."
fi
if [[ -t 0 ]]; then
    print
    read -r "?Press Enter to close. "
fi
exit "$exit_code"

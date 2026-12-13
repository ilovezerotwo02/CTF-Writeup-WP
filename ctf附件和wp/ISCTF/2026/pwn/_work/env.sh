#!/bin/bash
V=$HOME/pwn/venv
ls -la $V/bin/python*
cat $V/pyvenv.cfg
echo "=== pwntools ==="
$V/bin/python3 -c "import pwn; print(pwn version)" 2>/dev/null || $V/bin/python3 -c "import pwn; from pwn import version; print(version)"

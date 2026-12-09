"""Wrapper to run check.py and capture output."""
import sys
import subprocess

result = subprocess.run(
    [sys.executable, 'check.py'],
    capture_output=True,
    text=True
)

output = result.stdout
if result.stderr:
    output += "\nSTDERR:\n" + result.stderr

print(output)

with open('check_result.txt', 'w') as f:
    f.write(output)

sys.exit(result.returncode)

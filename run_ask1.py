"""Run the first ask.py test."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, 'ask.py', 'What is my meal limit?', '--as', 'E012'],
    capture_output=True,
    text=True
)

output = result.stdout + result.stderr

print(output)

with open('ask1_result.txt', 'w', encoding='utf-8') as f:
    f.write(output)

sys.exit(result.returncode)

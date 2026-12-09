"""Wrapper to run build_index and capture output."""
import sys
import subprocess

result = subprocess.run(
    [sys.executable, 'build_index.py'],
    capture_output=True,
    text=True
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr, file=sys.stderr)

with open('build_result.txt', 'w') as f:
    f.write(result.stdout)
    if result.stderr:
        f.write("\nSTDERR:\n")
        f.write(result.stderr)

print(f"\nExit code: {result.returncode}")
sys.exit(result.returncode)

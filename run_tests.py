import subprocess
import sys

tests = [
    ("Module 5 tests", ["pytest", "tests/test_module5.py", "-v"]),
    ("All tests", ["pytest"]),
    ("Check script", ["python", "check.py"]),
]

for name, cmd in tests:
    print(f"\n{'='*60}")
    print(f"Running: {name}")
    print('='*60)
    result = subprocess.run(cmd, capture_output=False)
    if result.returncode != 0:
        print(f"FAILED: {name}")
        sys.exit(1)

print(f"\n{'='*60}")
print("All tests passed!")
print('='*60)

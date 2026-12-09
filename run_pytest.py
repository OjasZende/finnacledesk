"""Run pytest programmatically and show results."""
import sys
import pytest

# Run pytest with verbose output
exit_code = pytest.main([
    'tests/test_module2.py',
    '-v',
    '--tb=short',
    '--color=no'
])

print(f"\n{'='*60}")
print(f"Pytest exit code: {exit_code}")
print(f"{'='*60}")

sys.exit(exit_code)

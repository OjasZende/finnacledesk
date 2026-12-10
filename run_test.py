import subprocess
import sys
result = subprocess.run([sys.executable, "-m", "pytest", "tests/test_module3a.py"], cwd=".")
sys.exit(result.returncode)

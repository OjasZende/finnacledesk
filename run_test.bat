@echo off
cd c:\Users\OJAS\Workspaces\FinnacleDesk
uv run pytest tests\test_module5.py::test_the_signature_is_hmac_sha256_in_hex -v

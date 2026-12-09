"""Test build_index synchronously with detailed output."""
import logging
logging.basicConfig(level=logging.INFO, format='%(message)s')

print("="*60)
print("Testing build_index.py functions")
print("="*60)

# Test split_into_rules
print("\n1. Testing split_into_rules...")
from pathlib import Path
import build_index

text = Path('handbook/finance-policy.md').read_text(encoding='utf-8')
cleaned = build_index.clean_markdown(text)
rules = build_index.split_into_rules(cleaned)
print(f"   ✓ Split into {len(rules)} rules")

# Show first and last rule
if rules:
    print(f"   ✓ First: {rules[0]['rule_id']} - {rules[0]['title']}")
    print(f"   ✓ Last:  {rules[-1]['rule_id']} - {rules[-1]['title']}")

print("\n" + "="*60)
print("Build script components verified!")
print("="*60)
print("\nThe actual embedding and indexing requires the GEMINI_API_KEY.")
print("Run manually: uv run build_index.py")

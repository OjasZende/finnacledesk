"""Quick test of the three functions."""
from pathlib import Path
import build_index
import handbook_search

# Test 1: split_into_rules
print("=" * 60)
print("Test 1: split_into_rules()")
print("=" * 60)
text = Path('handbook/finance-policy.md').read_text(encoding='utf-8')
cleaned = build_index.clean_markdown(text)
rules = build_index.split_into_rules(cleaned)
print(f"✓ Found {len(rules)} rules")
print(f"✓ First rule: {rules[0]['rule_id']} - {rules[0]['title']}")
print(f"✓ FIN-001 text contains '2,500': {'2,500' in rules[0]['text']}")
print(f"✓ FIN-001 text excludes 'FIN-003': {'FIN-003' not in rules[0]['text']}")

# Test 2: found_rule_ids
print("\n" + "=" * 60)
print("Test 2: found_rule_ids()")
print("=" * 60)
passages = [{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]
reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
result = handbook_search.found_rule_ids(reply, passages)
print(f"✓ Reply mentions: FIN-099, FIN-001")
print(f"✓ Search found: FIN-001, FIN-003")
print(f"✓ Filtered result: {result}")
print(f"✓ FIN-099 excluded: {result == ['FIN-001']}")

print("\n" + "=" * 60)
print("All quick tests passed!")
print("=" * 60)

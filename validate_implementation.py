"""Validate the three implemented functions."""
import sys
from pathlib import Path

# Test imports
try:
    import build_index
    import handbook_search
    print("✓ Imports successful")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

# Test 1: split_into_rules
print("\n" + "="*60)
print("TEST 1: split_into_rules()")
print("="*60)

try:
    text = Path('handbook/finance-policy.md').read_text(encoding='utf-8')
    cleaned = build_index.clean_markdown(text)
    rules = build_index.split_into_rules(cleaned)
    
    assert len(rules) == 12, f"Expected 12 rules, got {len(rules)}"
    print(f"✓ Found 12 rules")
    
    # Check FIN-001
    fin001 = next((r for r in rules if r['rule_id'] == 'FIN-001'), None)
    assert fin001 is not None, "FIN-001 not found"
    assert fin001['title'] == 'Meals', f"Expected title 'Meals', got '{fin001['title']}'"
    assert '2,500' in fin001['text'], "FIN-001 should contain '2,500'"
    assert 'FIN-003' not in fin001['text'], "FIN-001 should not contain 'FIN-003'"
    print(f"✓ FIN-001: title='{fin001['title']}', has '2,500', excludes 'FIN-003'")
    
    # Check all rules have required fields
    for rule in rules:
        assert 'rule_id' in rule
        assert 'title' in rule
        assert 'text' in rule
        assert 'full_content' in rule
        assert rule['full_content'].startswith(f"{rule['rule_id']} {rule['title']}")
    print(f"✓ All rules have required fields (rule_id, title, text, full_content)")
    
    print("✓✓ TEST 1 PASSED")
    
except AssertionError as e:
    print(f"✗✗ TEST 1 FAILED: {e}")
    sys.exit(1)
except Exception as e:
    print(f"✗✗ TEST 1 ERROR: {e}")
    sys.exit(1)

# Test 2: found_rule_ids
print("\n" + "="*60)
print("TEST 2: found_rule_ids()")
print("="*60)

try:
    # Test filtering out made-up IDs
    passages = [{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]
    reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
    result = handbook_search.found_rule_ids(reply, passages)
    
    assert result == ['FIN-001'], f"Expected ['FIN-001'], got {result}"
    print(f"✓ Filters out FIN-099 (not in passages): {result}")
    
    # Test deduplication
    reply2 = "See FIN-001 and FIN-003, also FIN-001 again"
    result2 = handbook_search.found_rule_ids(reply2, passages)
    assert result2 == ['FIN-001', 'FIN-003'], f"Expected ['FIN-001', 'FIN-003'], got {result2}"
    print(f"✓ Deduplicates FIN-001: {result2}")
    
    # Test order preservation
    reply3 = "FIN-003 then FIN-001"
    result3 = handbook_search.found_rule_ids(reply3, passages)
    assert result3 == ['FIN-003', 'FIN-001'], f"Expected ['FIN-003', 'FIN-001'], got {result3}"
    print(f"✓ Preserves first-mention order: {result3}")
    
    print("✓✓ TEST 2 PASSED")
    
except AssertionError as e:
    print(f"✗✗ TEST 2 FAILED: {e}")
    sys.exit(1)
except Exception as e:
    print(f"✗✗ TEST 2 ERROR: {e}")
    sys.exit(1)

# Test 3: search - basic structure check (no Chroma or API needed)
print("\n" + "="*60)
print("TEST 3: search() structure")
print("="*60)

try:
    import inspect
    
    # Check function signature
    sig = inspect.signature(handbook_search.search)
    params = list(sig.parameters.keys())
    assert params == ['question'], f"Expected parameter 'question', got {params}"
    print(f"✓ Function signature correct: search(question)")
    
    # Check it's not a stub anymore
    source = inspect.getsource(handbook_search.search)
    assert 'NotImplementedError' not in source, "Function still raises NotImplementedError"
    assert 'embed_question' in source, "Function should call embed_question()"
    assert 'open_collection' in source, "Function should call open_collection()"
    print(f"✓ Function implemented (calls embed_question and open_collection)")
    
    print("✓✓ TEST 3 PASSED")
    
except AssertionError as e:
    print(f"✗✗ TEST 3 FAILED: {e}")
    sys.exit(1)
except Exception as e:
    print(f"✗✗ TEST 3 ERROR: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("ALL VALIDATION TESTS PASSED!")
print("="*60)
print("\nNext: Run pytest for full integration tests")
print("Command: uv run pytest tests/test_module2.py")

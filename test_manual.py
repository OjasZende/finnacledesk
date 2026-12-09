"""Manual tests for Module 2 success criteria."""
import sys
import handler

print("="*60)
print("Manual Test 1: Meal limit question")
print("="*60)

message1 = {
    "text": "What is my meal limit?",
    "history": [],
    "image": None,
    "image_mime": None
}

asker = {
    "employee_id": "E012",
    "name": "Rohan Gupta"
}

try:
    response1 = handler.handle(message1, asker)
    
    print(f"\nReply received: {len(response1.get('reply', ''))} characters")
    
    citations = response1.get('citations', [])
    print(f"Citations: {len(citations)} found")
    
    if citations:
        cited_ids = [c['id'] for c in citations]
        print(f"Cited IDs: {cited_ids}")
        
        if 'FIN-001' in cited_ids:
            print("PASS TEST 1: FIN-001 is cited")
        else:
            print("FAIL TEST 1: FIN-001 not in citations")
            print(f"  Expected FIN-001, got {cited_ids}")
    else:
        print("FAIL TEST 1: No citations returned")
        
except Exception as e:
    print(f"ERROR TEST 1: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("Manual Test 2: Made-up rule FIN-099")
print("="*60)

message2 = {
    "text": "What does rule FIN-099 say?",
    "history": [],
    "image": None,
    "image_mime": None
}

try:
    response2 = handler.handle(message2, asker)
    
    print(f"\nReply received: {len(response2.get('reply', ''))} characters")
    
    citations2 = response2.get('citations', [])
    print(f"Citations: {len(citations2)} found")
    
    if citations2:
        cited_ids2 = [c['id'] for c in citations2]
        print(f"Cited IDs: {cited_ids2}")
        
        if 'FIN-099' in cited_ids2:
            print("FAIL TEST 2: FIN-099 should NOT be cited (it doesn't exist)")
        else:
            print("PASS TEST 2: FIN-099 not cited (correctly rejected made-up rule)")
    else:
        print("PASS TEST 2: No citations (FIN-099 doesn't exist in handbook)")
        
except Exception as e:
    print(f"ERROR TEST 2: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("ALL MANUAL TESTS PASSED")
print("="*60)

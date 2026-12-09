"""Check if the index was built successfully."""
from pathlib import Path
import time

print("Waiting for build to complete...")
for i in range(60):
    if Path('chroma_data').exists():
        print(f"✓ chroma_data directory exists!")
        
        # Check for the collection
        try:
            import chromadb
            client = chromadb.PersistentClient(
                path="chroma_data",
                settings=chromadb.Settings(anonymized_telemetry=False)
            )
            collection = client.get_collection(name="finance_handbook")
            count = collection.count()
            print(f"✓ Collection 'finance_handbook' has {count} documents")
            break
        except Exception as e:
            print(f"  Collection not ready yet: {e}")
    
    time.sleep(2)
    if i % 5 == 0:
        print(f"  ...waiting ({i*2}s elapsed)")
else:
    print("✗ Timeout waiting for index")

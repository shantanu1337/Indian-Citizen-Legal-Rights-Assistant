import urllib.request
import json
import time

test_cases = [
    {"query": "Is it legal for traffic police to ask to see my driving licence?"},
    {"query": "I ran into red light"},
    {"question": "Can a woman be arrested after sunset or before sunrise in India?"},
    {"question": "Police refusing to register FIR", "query": "Police refusing to register FIR", "mode": "hybrid", "top_k": 5}
]

print("--- Running Legal Assistant Backend Query Tests ---")

for idx, payload in enumerate(test_cases, 1):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request("http://127.0.0.1:8000/api/v1/query", data=data, headers={"Content-Type": "application/json"})
    
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            elapsed = time.time() - t0
            body = json.loads(resp.read().decode())
            status = resp.status
            print(f"[{idx}/4] OK {status} in {elapsed:.2f}s | Query: {list(payload.values())[0][:35]}... | Status: {body.get('status')} | Confidence: {body.get('confidence_score')}")
    except Exception as e:
        print(f"[{idx}/4] FAILED | Query: {payload} | Error: {e}")

print("--- Testing Complete ---")

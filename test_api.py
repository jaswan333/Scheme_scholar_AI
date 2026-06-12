"""
test_api.py  — full smoke test for all endpoints
Run: python test_api.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

PROFILE = {
    "age": 20, "gender": "Male", "education": "UG",
    "annual_income": 250000, "state": "Tamil Nadu", "category": "OBC"
}

# 1. Health
r = client.get("/")
assert r.status_code == 200, r.text
print("GET /            :", r.json()["status"])

# 2. Schemes list
r = client.get("/schemes?page=1&limit=3")
assert r.status_code == 200
d = r.json()
print(f"GET /schemes     : total={d['total']} | first={d['schemes'][0]['scheme_name'][:40]}")

# 3. Scheme detail
r = client.get("/scheme/CS001")
assert r.status_code == 200
print("GET /scheme/CS001:", r.json()["scheme_name"][:40])

# 4. Scheme 404
r = client.get("/scheme/XXXX")
assert r.status_code == 404
print("GET /scheme/XXXX : 404 ->", r.json()["detail"])

# 5. Recommend via full agent pipeline
r = client.post("/recommend", json=PROFILE)
assert r.status_code == 200, r.text
d = r.json()
top = d["recommendations"][0]
print(f"POST /recommend  : total_found={d['total_found']}")
print(f"  #1  : {top['scheme_name'][:40]}")
print(f"  Score   : {top['match_score']}")
print(f"  Reasons : {top['match_reasons']}")

# 6. Reminders
r = client.get("/reminders")
assert r.status_code == 200, r.text
d = r.json()
print(f"GET /reminders   : today={d['today']} | closing_soon={len(d['closing_soon'])} | open={len(d['open_now'])} | upcoming={len(d['upcoming'])}")

# 7. Chat stub
r = client.post("/chat", json={"question": "What documents do I need?"})
assert r.status_code == 200
print("POST /chat       :", r.json()["answer"][:70])

# 8. Agent audit trail check
from agents.orchestrator import SchemeOrchestrator
orch    = SchemeOrchestrator(top_n=5)
context = orch.run(PROFILE)
assert context["profile_valid"]
assert len(context["recommendations"]) <= 5
assert "audit_trail" in context
print(f"\nAgent pipeline audit trail:")
for step in context["audit_trail"]:
    print(f"  [{step['agent']}] {step['message']}")

print("\nAll tests passed.")

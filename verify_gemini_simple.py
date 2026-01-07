import requests
import json

API_URL = "http://127.0.0.1:8000/api/chat/ask"

def test_query(msg, name="John"):
    print(f"\n--- Testing: {msg} ---")
    try:
        res = requests.post(API_URL, json={
            "employeeEmail": "test@example.com", 
            "employeeName": name, 
            "message": msg
        })
        if res.status_code == 200:
            data = res.json()
            print(f"Type: {data.get('type')}")
            print(f"Answer: {data.get('answer')}")
            print(f"Sources: {data.get('sources')}")
        else:
            print(f"Error: {res.status_code} - {res.text}")
    except Exception as e:
        print(f"Exception: {e}")

test_query("Hello")
test_query("What is the holiday policy?")

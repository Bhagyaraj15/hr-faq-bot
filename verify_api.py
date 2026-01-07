import requests
import json
import os

BASE_URL = "http://127.0.0.1:8000/api"

def test_api():
    print("Testing API...")
    
    # 1. Upload KB
    try:
        files = {'file': ('sample_faq.xlsx', open('sample_faq.xlsx', 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        res = requests.post(f"{BASE_URL}/admin/upload-kb", files=files)
        print(f"Upload Status: {res.status_code}")
        print(f"Upload Response: {res.json()}")
    except Exception as e:
        print(f"Upload failed: {e}")

    # 2. Ask Question
    try:
        payload = {
            "employeeEmail": "test@example.com",
            "message": "What is the holiday policy?",
            "employeeName": "Test User"
        }
        res = requests.post(f"{BASE_URL}/chat/ask", json=payload)
        print(f"Chat Status: {res.status_code}")
        print(f"Chat Response: {res.json()}")
    except Exception as e:
        print(f"Chat failed: {e}")

if __name__ == "__main__":
    test_api()

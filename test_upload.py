import requests
import os

API_URL = "http://127.0.0.1:8000/api/admin/upload-kb"
FILE_PATH = "sample_faq.xlsx"

def test_upload():
    if not os.path.exists(FILE_PATH):
        print(f"File {FILE_PATH} not found.")
        return

    with open(FILE_PATH, 'rb') as f:
        files = {'file': (FILE_PATH, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        try:
            print(f"Uploading {FILE_PATH}...")
            res = requests.post(API_URL, files=files)
            print(f"Status: {res.status_code}")
            print(f"Response: {res.text}")
        except Exception as e:
            print(f"Exception: {e}")

if __name__ == "__main__":
    test_upload()

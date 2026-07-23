from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_api():
    try:
        response = client.post(
            "/api/v1/translate",
            json={
                "source_string": "Welcome back, <b>%1$s</b>!",
                "context_description": "A greeting on a homepage",
                "target_languages": "nl-NL, es-ES",
                "platform": "Android"
            }
        )
        print("Status Code:", response.status_code)
        print("Response:", response.text)
    except Exception as e:
        print("Request failed:", e)

if __name__ == "__main__":
    test_api()

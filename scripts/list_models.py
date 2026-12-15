import os
import httpx2
from dotenv import load_dotenv

load_dotenv()

base_url = os.getenv("OPENAI_BASE_URL", "").rstrip("/")
api_key = os.getenv("OPENAI_API_KEY")

if not base_url or not api_key:
    raise SystemExit("Missing API URL or API Key")

response = httpx2.get(
    f"{base_url}/models",
    headers={
        "Authorization": f"Bearer {api_key}"
    },
    timeout=30,
)

print("HTTP Status:", response.status_code)

if response.is_success:
    models = response.json().get("data", [])

    print("\nAvailable Models:\n")

    for model in models:
        print(model.get("id"))
else:
    print("Error:", response.text[:1000])

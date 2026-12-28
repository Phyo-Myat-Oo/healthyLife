import os
from google import genai

try:
    project_id = os.environ["GOOGLE_CLOUD_PROJECT"]
    location = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    client = genai.Client(vertexai=True, project=project_id, location=location)
    print(client.models.generate_content(model="gemini-2.5-flash", contents="Say hi").text)
except Exception as e:
    print(f"Error: {e}")

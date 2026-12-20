
import json
import urllib.request
import urllib.error
from app.services.bedrock_client import build_prompt

class OllamaStoryClient:
    """Generates capsule stories using a locally running Ollama model."""

    def __init__(
        self,
        model="qwen2.5:1.5b",
        base_url="http://localhost:11434",
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(self, title, captions):
        prompt = build_prompt(title, captions)

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.4,
                "num_predict": 400,
            },
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            f"{self.base_url}/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Could not connect to Ollama: {error}"
            ) from error

        story = result.get("response", "").strip()

        if not story:
            raise ValueError("Ollama returned an empty story")

        return story

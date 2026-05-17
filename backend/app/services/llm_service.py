import httpx
from typing import Optional


class LLMService:
    OLLAMA_URL = "http://localhost:11434/api/generate"
    DEFAULT_MODEL = "llama3.1"

    @staticmethod
    def generate_insights(prompt: str, model: Optional[str] = None) -> str:
        if model is None:
            model = LLMService.DEFAULT_MODEL

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }

        try:
            with httpx.Client(timeout=120.0) as client:  # 120s pour laisser respirer le CPU
                response = client.post(LLMService.OLLAMA_URL, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip() or "[Aucune réponse générée par le LLM]"

        except httpx.HTTPError as e:
            return f"[Erreur lors de l'appel à Ollama : {e}]"
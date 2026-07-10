import json
import logging

import httpx

from app.ai_pipeline.llm_client import LLMClient
from app.core.config import settings

logger = logging.getLogger(__name__)


class OllamaClient(LLMClient):
    """Modelo local (ex.: Qwen, Llama via Ollama) usado na pré-triagem:
    decide se vale a pena gastar uma chamada de GPT nesta oportunidade.
    Mais barato e rápido, tolerável ter mais falsos positivos aqui —
    o GPT refina depois."""

    def __init__(self, model: str = "qwen2.5:7b"):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = model

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        resp = httpx.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "system": system_prompt,
                "prompt": user_prompt,
                "format": "json",
                "stream": False,
            },
            timeout=60.0,
        )
        resp.raise_for_status()
        raw_response = resp.json()["response"]
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            logger.error("Resposta do modelo local não é JSON válido: %s", raw_response)
            raise

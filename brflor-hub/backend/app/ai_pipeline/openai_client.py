import json
import logging

from openai import OpenAI

from app.ai_pipeline.llm_client import LLMClient
from app.core.config import settings

logger = logging.getLogger(__name__)


class OpenAIClient(LLMClient):
    """Chama a API da OpenAI em modo JSON estrito.

    Requer OPENAI_API_KEY configurada no .env. Usado na etapa "fina" do
    pipeline híbrido — depois que o modelo local já pré-filtrou o volume
    (ver app/collectors/*.py e app/ai_pipeline/local_prefilter.py).
    """

    def __init__(self, model: str = "gpt-4o-mini"):
        if not settings.OPENAI_API_KEY:
            raise RuntimeError(
                "OPENAI_API_KEY não configurada. Defina no .env antes de "
                "usar o OpenAIClient."
            )
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = model

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        response = self.client.chat.completions.create(
            model=self.model,
            response_format={"type": "json_object"},
            temperature=0.2,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            logger.error("Resposta da IA não é JSON válido: %s", content)
            raise

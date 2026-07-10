"""Interface abstrata para o modelo de linguagem usado no pipeline.

Qualquer provedor (OpenAI, Ollama local, etc.) implementa `complete_json`,
retornando um dict já parseado. Isso permite:
  1. Trocar de provedor sem alterar app/ai_pipeline/pipeline.py
  2. Testar o pipeline inteiro com um FakeLLMClient, sem chamar rede
"""
from abc import ABC, abstractmethod


class LLMClient(ABC):
    @abstractmethod
    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        """Envia o prompt e retorna a resposta já parseada como dict.
        Implementações devem forçar o modelo a responder em JSON puro."""
        raise NotImplementedError

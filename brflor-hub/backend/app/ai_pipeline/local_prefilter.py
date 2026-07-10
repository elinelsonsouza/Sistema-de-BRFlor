from app.ai_pipeline.company_profile import profile_prompt_block
from app.ai_pipeline.llm_client import LLMClient

PREFILTER_SYSTEM_PROMPT = """Você é um triador rápido de editais e licitações.
Sua única tarefa é decidir se um texto PODE ter relação com o perfil de uma empresa
de tecnologia. Seja permissivo: na dúvida, responda relevante=true — o refinamento
fino acontece em uma etapa posterior. Responda SOMENTE em JSON, sem nenhum texto
adicional, no formato exato:
{"relevante": true ou false, "motivo": "uma frase curta"}"""


def is_potentially_relevant(client: LLMClient, title: str, raw_text: str) -> bool:
    """Pré-triagem local: filtra o volume antes de gastar uma chamada de GPT.
    Roda com um modelo local (Ollama) na configuração híbrida aprovada."""
    user_prompt = (
        f"{profile_prompt_block()}\n\n"
        f"Título da oportunidade: {title}\n"
        f"Trecho do texto: {raw_text[:1500]}"
    )
    result = client.complete_json(PREFILTER_SYSTEM_PROMPT, user_prompt)
    return bool(result.get("relevante", True))

from typing import Optional

from pydantic import BaseModel, Field

from app.ai_pipeline.company_profile import profile_prompt_block
from app.ai_pipeline.llm_client import LLMClient

ANALYSIS_SYSTEM_PROMPT = """Você é um analista de negócios sênior especializado em
editais, licitações e programas de fomento no Brasil. Você analisa uma oportunidade
publicada e a interpreta sob a ótica de uma empresa de tecnologia específica.

Responda SOMENTE em JSON válido, sem nenhum texto fora do JSON, seguindo
exatamente este formato:

{
  "opportunity_type": "licitacao" | "edital_inovacao" | "fomento" | "chamada_privada" | "outro",
  "thematic_area": "uma das competências da empresa que melhor descreve a oportunidade, ou 'não relacionado'",
  "adherence_score": 0 a 100 (quão aderente a oportunidade é ao perfil da empresa),
  "summary": "resumo executivo em linguagem simples, 2 a 4 frases",
  "requirements": ["lista curta de documentos/critérios de participação exigidos"],
  "risks": ["lista curta de riscos ou pontos de atenção para a empresa"]
}

Critérios para adherence_score:
- 80-100: forte aderência direta a uma ou mais competências da empresa.
- 40-79: aderência parcial ou indireta (a empresa poderia participar em consórcio,
  ou a oportunidade é próxima mas não exata).
- 0-39: pouca ou nenhuma relação com o perfil da empresa.

Se o texto não tiver informação suficiente para preencher requirements ou risks,
retorne uma lista vazia — nunca invente informação que não está no texto."""


class AnalysisResult(BaseModel):
    opportunity_type: str
    thematic_area: str
    adherence_score: int = Field(ge=0, le=100)
    summary: str
    requirements: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)


def analyze_opportunity(
    client: LLMClient, title: str, organ: Optional[str], raw_text: str
) -> AnalysisResult:
    """Roda a análise fina (etapa 2 do pipeline híbrido) sobre uma
    oportunidade que já passou pela pré-triagem local."""
    user_prompt = (
        f"{profile_prompt_block()}\n\n"
        f"--- Oportunidade a analisar ---\n"
        f"Título: {title}\n"
        f"Órgão/instituição: {organ or 'não informado'}\n"
        f"Texto: {raw_text[:6000]}"
    )
    raw_result = client.complete_json(ANALYSIS_SYSTEM_PROMPT, user_prompt)
    return AnalysisResult.model_validate(raw_result)

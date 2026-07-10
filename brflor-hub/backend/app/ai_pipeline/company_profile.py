"""Perfil de competências da BRFlor.

Usado pelo pipeline de IA como referência para classificar e pontuar
a aderência de cada oportunidade. Mantido como dado simples (não modelo
de banco) na Fase 2 para facilitar iteração; migra para tabela editável
pelo admin na Fase 4, conforme roadmap.
"""

COMPANY_NAME = "BRFlor"

COMPANY_DESCRIPTION = (
    "Empresa de tecnologia que desenvolve soluções digitais aplicadas a "
    "cadeias produtivas florestais e ambientais."
)

COMPETENCIES = [
    "Rastreabilidade",
    "Cadeia de custódia",
    "Economia circular",
    "Bioeconomia",
    "Gestão ambiental",
    "Inteligência artificial",
    "Georreferenciamento",
    "Internet das coisas (IoT)",
    "Automação",
    "Business intelligence",
    "Plataformas web",
    "Aplicativos mobile",
    "Integração de sistemas",
    "Transformação digital",
    "Soluções GovTech",
    "Soluções ClimateTech",
]


def profile_prompt_block() -> str:
    """Bloco de texto com o perfil da empresa, injetado nos prompts da IA."""
    competencias = "\n".join(f"- {c}" for c in COMPETENCIES)
    return (
        f"Empresa: {COMPANY_NAME}\n"
        f"Descrição: {COMPANY_DESCRIPTION}\n"
        f"Competências técnicas:\n{competencias}"
    )

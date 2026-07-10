import enum
import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    Numeric,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    func,
)
from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

# Usa JSONB no Postgres (produção) e cai para JSON genérico em outros bancos
# (ex.: SQLite em testes), mantendo o mesmo código de aplicação.
PortableJSON = JSON().with_variant(JSONB, "postgresql")

from app.core.database import Base


class AnalysisStatus(str, enum.Enum):
    novo = "novo"
    em_analise = "em_analise"
    aderente = "aderente"
    nao_aderente = "nao_aderente"
    em_captacao = "em_captacao"
    encerrado = "encerrado"


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    source_id = Column(UUID(as_uuid=True), ForeignKey("sources.id"), nullable=False)
    source = relationship("Source")

    external_id = Column(String, index=True)  # id na fonte original, p/ evitar duplicidade
    title = Column(String, nullable=False)
    organ = Column(String)  # órgão publicador
    opportunity_type = Column(String)  # licitacao | edital_inovacao | fomento | chamada_privada
    thematic_area = Column(String)  # rastreabilidade, IoT, GovTech etc.

    summary = Column(Text)  # resumo executivo gerado pela IA
    raw_text = Column(Text)  # texto extraído do documento original
    source_url = Column(String)

    estimated_value = Column(Numeric(14, 2), nullable=True)
    deadline = Column(Date, nullable=True)

    adherence_score = Column(Integer, nullable=True)  # 0-100, calculado pela IA
    analysis_status = Column(
        Enum(AnalysisStatus), default=AnalysisStatus.novo, nullable=False
    )

    requirements = Column(PortableJSON, nullable=True)  # docs/critérios exigidos
    risks = Column(PortableJSON, nullable=True)  # riscos/pontos críticos identificados

    collected_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

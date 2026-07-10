import uuid

from sqlalchemy import Column, String, Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Source(Base):
    """Representa uma fonte monitorada (ex.: PNCP, ComprasGov, DOU)."""

    __tablename__ = "sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String, unique=True, nullable=False)  # ex: "pncp"
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # licitacao | fomento | edital_inovacao | diario_oficial
    is_active = Column(Boolean, default=True)
    last_collected_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

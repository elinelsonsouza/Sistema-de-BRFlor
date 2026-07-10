from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass
class RawOpportunity:
    """Formato normalizado que todo coletor deve produzir,
    independentemente da fonte original."""

    external_id: str
    title: str
    organ: Optional[str]
    source_url: Optional[str]
    raw_text: str
    estimated_value: Optional[Decimal] = None
    deadline: Optional[date] = None
    opportunity_type: str = "licitacao"


class BaseCollector(ABC):
    """Toda nova fonte (ComprasGov, DOU, FINEP...) implementa esta interface.
    Isso permite adicionar fontes sem alterar o núcleo do sistema."""

    source_code: str

    @abstractmethod
    def fetch_new(self) -> list[RawOpportunity]:
        """Busca oportunidades novas/atualizadas na fonte."""
        raise NotImplementedError

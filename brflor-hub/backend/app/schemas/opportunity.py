import uuid
import datetime
from decimal import Decimal
from typing import Optional, Any

from pydantic import BaseModel

from app.models.opportunity import AnalysisStatus


class OpportunityOut(BaseModel):
    id: uuid.UUID
    title: str
    organ: Optional[str] = None
    opportunity_type: Optional[str] = None
    thematic_area: Optional[str] = None
    summary: Optional[str] = None
    source_url: Optional[str] = None
    estimated_value: Optional[Decimal] = None
    deadline: Optional[datetime.date] = None
    adherence_score: Optional[int] = None
    analysis_status: AnalysisStatus
    requirements: Optional[Any] = None
    risks: Optional[Any] = None
    collected_at: datetime.datetime

    class Config:
        from_attributes = True


class OpportunityUpdate(BaseModel):
    analysis_status: Optional[AnalysisStatus] = None
    adherence_score: Optional[int] = None


class DashboardSummary(BaseModel):
    total_opportunities: int
    new_last_7_days: int
    upcoming_deadlines_30_days: int
    average_adherence_score: Optional[float] = None
    by_status: dict[str, int]
    by_thematic_area: dict[str, int]

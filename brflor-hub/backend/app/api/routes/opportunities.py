import datetime
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.core.database import get_db
from app.models.opportunity import AnalysisStatus, Opportunity
from app.models.user import UserRole
from app.schemas.opportunity import OpportunityOut, OpportunityUpdate
from app.workers.tasks import analyze_pending_opportunities, collect_pncp

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


@router.get("", response_model=list[OpportunityOut])
def list_opportunities(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
    thematic_area: Optional[str] = None,
    status_filter: Optional[AnalysisStatus] = Query(None, alias="status"),
    min_score: Optional[int] = None,
    deadline_before: Optional[datetime.date] = None,
    search: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
):
    query = db.query(Opportunity)

    if thematic_area:
        query = query.filter(Opportunity.thematic_area == thematic_area)
    if status_filter:
        query = query.filter(Opportunity.analysis_status == status_filter)
    if min_score is not None:
        query = query.filter(Opportunity.adherence_score >= min_score)
    if deadline_before:
        query = query.filter(Opportunity.deadline <= deadline_before)
    if search:
        like = f"%{search}%"
        query = query.filter(Opportunity.title.ilike(like))

    query = query.order_by(Opportunity.collected_at.desc())
    return query.offset(offset).limit(limit).all()


@router.get("/{opportunity_id}", response_model=OpportunityOut)
def get_opportunity(
    opportunity_id: uuid.UUID,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    return opp


@router.patch("/{opportunity_id}", response_model=OpportunityOut)
def update_opportunity(
    opportunity_id: uuid.UUID,
    payload: OpportunityUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_role(UserRole.admin, UserRole.analista)),
):
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(opp, field, value)

    db.commit()
    db.refresh(opp)
    return opp


@router.post("/collect/pncp", status_code=202)
def trigger_pncp_collection(
    _=Depends(require_role(UserRole.admin, UserRole.analista)),
):
    """Dispara a coleta do PNCP de forma assíncrona (via Celery)."""
    task = collect_pncp.delay()
    return {"task_id": task.id, "status": "coleta disparada"}


@router.post("/analyze", status_code=202)
def trigger_ai_analysis(
    limit: int = 20,
    _=Depends(require_role(UserRole.admin, UserRole.analista)),
):
    """Dispara o pipeline de IA sobre oportunidades pendentes (status 'novo'),
    de forma assíncrona (via Celery). Requer OPENAI_API_KEY configurada."""
    task = analyze_pending_opportunities.delay(limit=limit)
    return {"task_id": task.id, "status": "análise disparada"}

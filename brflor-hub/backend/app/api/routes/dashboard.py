import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.opportunity import Opportunity
from app.schemas.opportunity import DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(db: Session = Depends(get_db), _=Depends(get_current_user)):
    today = datetime.date.today()
    seven_days_ago = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)
    thirty_days_ahead = today + datetime.timedelta(days=30)

    total = db.query(func.count(Opportunity.id)).scalar()
    new_last_7 = (
        db.query(func.count(Opportunity.id))
        .filter(Opportunity.collected_at >= seven_days_ago)
        .scalar()
    )
    upcoming = (
        db.query(func.count(Opportunity.id))
        .filter(Opportunity.deadline.between(today, thirty_days_ahead))
        .scalar()
    )
    avg_score = db.query(func.avg(Opportunity.adherence_score)).scalar()

    by_status_rows = (
        db.query(Opportunity.analysis_status, func.count(Opportunity.id))
        .group_by(Opportunity.analysis_status)
        .all()
    )
    by_area_rows = (
        db.query(Opportunity.thematic_area, func.count(Opportunity.id))
        .group_by(Opportunity.thematic_area)
        .all()
    )

    return DashboardSummary(
        total_opportunities=total or 0,
        new_last_7_days=new_last_7 or 0,
        upcoming_deadlines_30_days=upcoming or 0,
        average_adherence_score=float(avg_score) if avg_score is not None else None,
        by_status={str(status.value): count for status, count in by_status_rows},
        by_thematic_area={(area or "não classificado"): count for area, count in by_area_rows},
    )

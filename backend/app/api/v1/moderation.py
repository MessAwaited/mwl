from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.infrastructure import InfrastructureObject
from app.models.moderation import ModerationReport
from app.models.review import Review
from app.schemas.moderation import ModerationReportCreate, ModerationReportOut
from app.api.v1.deps import get_current_superuser
from app.utils.security import get_current_user

router = APIRouter()


@router.post("/report", response_model=ModerationReportOut)
def send_report(
    data: ModerationReportCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    report = ModerationReport(
        target_type=data.target_type,
        target_id=data.target_id,
        reason=data.reason,
        status="pending",
        reporter_id=current_user.id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/reports", response_model=list[ModerationReportOut])
def list_reports(status: str | None = None, db: Session = Depends(get_db), admin=Depends(get_current_superuser)):
    q = db.query(ModerationReport)
    if status:
        q = q.filter(ModerationReport.status == status)
    return q.order_by(ModerationReport.created_at.desc()).all()


@router.post("/objects/{object_id}/verify", response_model=ModerationReportOut)
def verify_object(object_id: int, approve: bool = True, db: Session = Depends(get_db), admin=Depends(get_current_superuser)):
    obj = db.get(InfrastructureObject, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    obj.is_verified = approve
    db.add(obj)

    report = ModerationReport(
        target_type="object",
        target_id=object_id,
        reason="auto-verify",
        status="approved" if approve else "rejected",
        resolved_by_id=admin.id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.post("/reviews/{review_id}/verify", response_model=ModerationReportOut)
def verify_review(review_id: int, approve: bool = True, db: Session = Depends(get_db), admin=Depends(get_current_superuser)):
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")
    review.is_verified = approve
    db.add(review)

    report = ModerationReport(
        target_type="review",
        target_id=review_id,
        reason="auto-verify",
        status="approved" if approve else "rejected",
        resolved_by_id=admin.id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

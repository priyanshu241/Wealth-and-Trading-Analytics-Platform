from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.proposed_change import ProposedChange
from app.schemas.proposal import ProposalResponse

router = APIRouter(prefix="/api/client", tags=["Client"])

@router.get("/proposals", response_model=List[ProposalResponse])
async def get_client_proposals(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "client":
        raise HTTPException(
            status_code=403,
            detail="Only clients can view proposals"
        )

    proposals = (
        db.query(ProposedChange)
        .filter(ProposedChange.client_id == current_user.id)
        .order_by(ProposedChange.proposed_at.desc())
        .all()
    )

    return proposals


from sqlalchemy import select

from app.extensions import db
from app.models import Lender


def can_manage_lender(user_id: int, lender_id: int) -> bool:
    """Return whether the user owns this lender."""
    lender = db.session.execute(
        select(Lender).where(Lender.id == lender_id)
    ).scalar_one_or_none()

    if lender is None:
        return False

    return lender.owner_user_id == user_id


def require_lender_access(user_id: int, lender_id: int) -> None:
    """Raise PermissionError if the user does not own this lender."""
    if not can_manage_lender(user_id, lender_id):
        raise PermissionError(
            "You are not authorized to manage this lender."
        )

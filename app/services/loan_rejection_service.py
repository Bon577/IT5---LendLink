
from sqlalchemy import select

from app.extensions import db
from app.models import Loan
from app.services.authorization_service import require_lender_access


def reject_loan(
    loan_id: int,
    actor_user_id: int,
    reason: str,
) -> Loan:
    try:
        loan = db.session.execute(
            select(Loan)
            .where(Loan.id == loan_id)
            .with_for_update()
        ).scalar_one_or_none()

        if loan is None:
            raise ValueError("Loan not found.")

        # Only the lender's owner may reject this loan.
        require_lender_access(actor_user_id, loan.lender_id)

        if loan.status != "pending":
            raise ValueError("Only pending loans can be rejected.")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("A rejection reason is required.")

        loan.rejection_reason = reason.strip()
        loan.status = "rejected"

        db.session.commit()
        return loan

    except Exception:
        db.session.rollback()
        raise

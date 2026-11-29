
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select

from app.extensions import db
from app.models import Loan, Disbursement
from app.services.authorization_service import require_lender_access


def record_disbursement(
    loan_id: int,
    amount,
    disbursed_at: datetime,
    recorded_by_user_id: int,
    reference_number: str | None = None,
) -> Disbursement:
    """Record an approved loan's disbursement and activate the loan."""

    try:
        loan = db.session.execute(
            select(Loan)
            .where(Loan.id == loan_id)
            .with_for_update()
        ).scalar_one_or_none()

        if loan is None:
            raise ValueError("Loan not found.")

        if recorded_by_user_id is None:
            raise ValueError("The recording user is required.")

        require_lender_access(recorded_by_user_id, loan.lender_id)

        if loan.status != "approved":
            raise ValueError("Only approved loans can be disbursed.")

        if loan.disbursement is not None:
            raise ValueError("This loan has already been disbursed.")

        if len(loan.installments) != loan.term_months:
            raise ValueError(
                "A complete repayment schedule is required before disbursement."
            )

        amount = Decimal(str(amount))

        if not amount.is_finite() or amount <= 0:
            raise ValueError("Disbursement amount must be positive.")

        if amount != Decimal(str(loan.principal)):
            raise ValueError(
                "Disbursement amount must equal the approved loan principal."
            )

        if (
            not isinstance(disbursed_at, datetime)
            or disbursed_at.tzinfo is None
            or disbursed_at.utcoffset() is None
        ):
            raise ValueError(
                "Disbursement date must include a timezone."
            )

        if reference_number is not None:
            reference_number = reference_number.strip() or None

        disbursement = Disbursement(
            loan_id=loan.id,
            amount=amount,
            disbursed_at=disbursed_at,
            reference_number=reference_number,
            recorded_by_user_id=recorded_by_user_id,
        )

        loan.status = "active"
        loan.disbursed_at = disbursed_at

        db.session.add(disbursement)
        db.session.flush()
        db.session.commit()

        return disbursement

    except Exception:
        db.session.rollback()
        raise

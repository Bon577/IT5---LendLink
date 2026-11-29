
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from app.extensions import db
from app.models import Installment, Loan


def update_overdue_statuses(as_of: date | None = None) -> int:
    """
    Update installment statuses based on their due dates.

    Returns the number of installments whose status changed.
    Does not charge late fees or modify payment amounts.
    """
    as_of = as_of or date.today()
    changed = 0

    try:
        installments = db.session.execute(
            select(Installment)
            .join(Loan, Installment.loan_id == Loan.id)
            .where(Loan.status == "active")
            .order_by(Installment.due_date, Installment.id)
            .with_for_update()
        ).scalars().all()

        for installment in installments:
            outstanding = (
                Decimal(str(installment.amount_due))
                - Decimal(str(installment.amount_paid))
            )

            if outstanding <= 0:
                new_status = "paid"
            elif installment.due_date < as_of:
                new_status = "overdue"
            elif installment.due_date <= as_of:
                new_status = "pending"
            else:
                new_status = "upcoming"

            if installment.status != new_status:
                installment.status = new_status
                changed += 1

        db.session.commit()
        return changed

    except Exception:
        db.session.rollback()
        raise

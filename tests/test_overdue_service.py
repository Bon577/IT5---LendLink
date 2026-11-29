
from datetime import date
from decimal import Decimal

from app.models import Installment
from app.services.overdue_service import update_overdue_statuses


def get_first_installment(session, active_loan):
    return session.get(
        Installment,
        active_loan["installment_ids"][0],
    )


def test_past_due_unpaid_installment_becomes_overdue(
    session, active_loan
):
    installment = get_first_installment(session, active_loan)

    assert installment is not None

    update_overdue_statuses(as_of=date(2026, 1, 16))

    session.refresh(installment)
    assert installment.status == "overdue"


def test_installment_due_today_becomes_pending(
    session, active_loan
):
    installment = get_first_installment(session, active_loan)

    assert installment is not None

    update_overdue_statuses(as_of=date(2026, 1, 15))

    session.refresh(installment)
    assert installment.status == "pending"


def test_paid_installment_does_not_become_overdue(
    session, active_loan
):
    installment = get_first_installment(session, active_loan)

    assert installment is not None

    installment.amount_paid = Decimal("1000.00")
    session.commit()

    update_overdue_statuses(as_of=date(2026, 1, 20))

    session.refresh(installment)
    assert installment.status == "paid"

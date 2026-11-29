
from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from app.extensions import db
from app.models import Disbursement, Installment, Loan
from app.services.disbursement_service import record_disbursement
from app.services.loan_approval_service import approve_loan


@pytest.fixture
def approved_loan(session, pending_loan):
    loan_id = pending_loan

    approve_loan(
        loan_id=loan_id,
        approved_principal=Decimal("10000.00"),
        monthly_interest_rate=Decimal("2"),
        term_months=6,
        first_due_date=date(2026, 12, 31),
    )

    return loan_id


def test_disbursement_activates_approved_loan(
    session, approved_loan, active_loan
):
    # Use the staff user created by the shared fixture.
    recorded_by_user_id = active_loan["staff_user_id"]

    disbursement = record_disbursement(
        loan_id=approved_loan,
        amount=Decimal("10000.00"),
        disbursed_at=datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc),
        recorded_by_user_id=recorded_by_user_id,
        reference_number="DISB-001",
    )

    loan = session.get(Loan, approved_loan)

    assert disbursement.amount == Decimal("10000.00")
    assert disbursement.reference_number == "DISB-001"
    assert loan.status == "active"
    assert loan.disbursed_at == disbursement.disbursed_at


def test_duplicate_disbursement_is_rejected(
    session, approved_loan, active_loan
):
    arguments = {
        "loan_id": approved_loan,
        "amount": Decimal("10000.00"),
        "disbursed_at": datetime(
            2026, 11, 29, 10, 0, tzinfo=timezone.utc
        ),
        "recorded_by_user_id": active_loan["staff_user_id"],
    }

    record_disbursement(**arguments)

    with pytest.raises(ValueError, match="Only approved loans"):
        record_disbursement(**arguments)

    assert (
        session.query(Disbursement)
        .filter_by(loan_id=approved_loan)
        .count()
        == 1
    )


def test_wrong_disbursement_amount_is_rejected(
    session, approved_loan, active_loan
):
    with pytest.raises(
    ValueError,
    match="must equal the approved loan principal",
    ):
        record_disbursement(
            loan_id=approved_loan,
            amount=Decimal("9000.00"),
            disbursed_at=datetime(
                2026, 11, 29, 10, 0, tzinfo=timezone.utc
            ),
            recorded_by_user_id=active_loan["staff_user_id"],
        )

    session.expire_all()
    loan = session.get(Loan, approved_loan)

    assert loan.status == "approved"
    assert (
        session.query(Disbursement)
        .filter_by(loan_id=approved_loan)
        .count()
        == 0
    )


from app.extensions import db


class PaymentAllocation(db.Model):
    __tablename__ = "payment_allocations"

    id = db.Column(db.Integer, primary_key=True)

    payment_id = db.Column(
        db.Integer,
        db.ForeignKey("payments.id"),
        nullable=False,
        index=True,
    )

    installment_id = db.Column(
        db.Integer,
        db.ForeignKey("installments.id"),
        nullable=False,
        index=True,
    )

    amount = db.Column(db.Numeric(12, 2), nullable=False)

    payment = db.relationship("Payment", back_populates="allocations")
    installment = db.relationship("Installment", back_populates="allocations")

    def __repr__(self):
        return (
            f"<PaymentAllocation payment={self.payment_id} "
            f"installment={self.installment_id} amount={self.amount}>"
        )

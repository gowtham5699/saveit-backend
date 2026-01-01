from sqlalchemy.orm import Session
from datetime import datetime
from app.models.budget import Budget
from app.models.transaction import Transaction
from sqlalchemy import sa

def get_budget_alerts(db: Session, user_id: str, month: int, year: int):
    alerts = []
    budgets = db.query(Budget).filter_by(user_id=user_id, month=month, year=year).all()

    for b in budgets:
        spent = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user_id,
                Transaction.transaction_date.month == month,
                Transaction.transaction_date.year == year,
                Transaction.category_id == b.category_id,
                Transaction.type == "expense",
            )
            .with_entities(sa.func.sum(Transaction.amount))
            .scalar() or 0
        )

        if spent > 0.8 * float(b.monthly_limit):
            alerts.append({
                "category": b.category.name,
                "spent": spent,
                "limit": float(b.monthly_limit),
                "status": "warning" if spent < b.monthly_limit else "over"
            })
        
    return alerts

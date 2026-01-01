from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.transaction import Transaction
from app.models.credit_card import CreditCard
from app.models.user import User
from sqlalchemy import func
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.jwt import SECRET_KEY, ALGORITHM
from jose import jwt, JWTError
from fastapi import HTTPException, status
from app.auth.dependencies import get_current_user_id

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

security = HTTPBearer()

router = APIRouter(prefix="/analytics", tags=["Analytics"])

# Dependency to get user_id from JWT
def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str | None = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        return user_id

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

@router.get("/summary")
def get_summary(db: Session = Depends(get_db), user_id: str = Depends(get_current_user_id)):
    total_income = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "income"
    ).scalar() or 0

    total_expense = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "expense"
    ).scalar() or 0

    total_balance = total_income - total_expense

    return {
        "total_balance": float(total_balance),
        "total_income": float(total_income),
        "total_expense": float(total_expense),
    }
    
@router.get("/category-breakdown")
def category_breakdown(db: Session = Depends(get_db), user_id: str = Depends(get_current_user_id)):
    result = (
        db.query(Transaction.category_id, func.sum(Transaction.amount))
        .filter(Transaction.user_id == user_id, Transaction.type == "expense")
        .group_by(Transaction.category_id)
        .all()
    )

    data = [{"category_id": cid, "amount": float(amount)} for cid, amount in result]
    return data

from sqlalchemy import extract

@router.get("/monthly-trends")
def monthly_trends(db: Session = Depends(get_db), user_id: str = Depends(get_current_user_id), year: int = None):
    import datetime
    if year is None:
        year = datetime.date.today().year

    result = (
        db.query(extract("month", Transaction.transaction_date).label("month"),
                 func.sum(Transaction.amount).label("amount"),
                 Transaction.type)
        .filter(Transaction.user_id == user_id,
                extract("year", Transaction.transaction_date) == year)
        .group_by("month", Transaction.type)
        .all()
    )

    # Format for frontend
    trend = {
        m: {"income": 0, "expense": 0}
        for m in range(1, 13)
    }

    for month, amount, t_type in result:
        trend[int(month)][t_type] = float(amount)

    # Convert to sorted list for 12 months
    return [{"month": m, **trend[m]} for m in range(1, 13)]

@router.get("/credit-card-usage")
def credit_card_usage(db: Session = Depends(get_db), user_id: str = Depends(get_current_user_id)):
    cards = db.query(CreditCard).filter(CreditCard.user_id == user_id).all()
    data = []
    for c in cards:
        spent = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.credit_card_id == c.id,
            Transaction.type == "expense"
        ).scalar() or 0
        data.append({
            "id": c.id,
            "name": c.name,
            "last_four": c.last_four,
            "limit": float(c.credit_limit or 0),
            "used": float(spent)
        })
    return data

@router.get("/recent-transactions")
def recent_transactions(db: Session = Depends(get_db), user_id: str = Depends(get_current_user_id), limit: int = 10):
    txs = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.transaction_date.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": tx.id,
            "amount": float(tx.amount),
            "type": tx.type.value,
            "description": tx.description,
            "category_id": tx.category_id,
            "credit_card_id": tx.credit_card_id,
            "transaction_date": tx.transaction_date.isoformat()
        } for tx in txs
    ]

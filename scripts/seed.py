import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.models.category import Category
from app.models.credit_card import CreditCard
from app.models.transaction import Transaction
from app.auth.hash import hash_password


def seed():
    db: Session = SessionLocal()

    try:
        # ----------------------
        # USER
        # ----------------------
        user = User(
            id=uuid.uuid4(),
            first_name="Gowtham",
            last_name="Ravella",
            email="demo@saveit.com",
            hashed_password=hash_password("password123"),
        )
        db.add(user)
        db.flush()

        # ----------------------
        # CATEGORIES
        # ----------------------
        categories = [
            Category(name="Food", user_id=user.id),
            Category(name="Transport", user_id=user.id),
            Category(name="Entertainment", user_id=user.id),
            Category(name="Bills", user_id=user.id),
        ]
        db.add_all(categories)
        db.flush()

        cat_map = {c.name: c.id for c in categories}

        # ----------------------
        # CREDIT CARDS (NO REAL DATA)
        # ----------------------
        cards = [
            CreditCard(
                user_id=user.id,
                name="Chase Freedom",
                last_four="5432",
                credit_limit=3000,
            ),
            CreditCard(
                user_id=user.id,
                name="AmEx Blue",
                last_four="9876",
                credit_limit=5000,
            ),
        ]
        db.add_all(cards)
        db.flush()

        # ----------------------
        # TRANSACTIONS
        # ----------------------
        transactions = []

        today = datetime.utcnow()

        # Income
        transactions.append(
            Transaction(
                user_id=user.id,
                amount=5200,
                type="income",
                description="Monthly Salary",
                transaction_date=today - timedelta(days=3),
            )
        )

        # Expenses
        expenses = [
            ("Food", 120),
            ("Transport", 60),
            ("Entertainment", 200),
            ("Bills", 900),
            ("Food", 80),
        ]

        for i, (cat, amt) in enumerate(expenses):
            transactions.append(
                Transaction(
                    user_id=user.id,
                    category_id=cat_map[cat],
                    amount=amt,
                    type="expense",
                    description=f"{cat} expense",
                    transaction_date=today - timedelta(days=i + 1),
                    credit_card_id=cards[i % len(cards)].id,
                )
            )

        db.add_all(transactions)
        db.commit()

        print("✅ Database seeded successfully")

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    seed()
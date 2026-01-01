from datetime import datetime
from sqlalchemy import String, Numeric, Date, Enum, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.user import User
from app.database import Base
from app.models.credit_card import CreditCard
from app.models.category import Category
import enum

class TransactionType(str, enum.Enum):
    income = "income"
    expense = "expense"

class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id: Mapped[str] = mapped_column(ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    credit_card_id: Mapped[str] = mapped_column(ForeignKey("credit_cards.id", ondelete="SET NULL"), nullable=True)

    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    transaction_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    # ORM backrefs
    user: Mapped[User] = relationship("User", backref="transactions")
    category: Mapped[Category] = relationship("Category", backref="transactions")
    credit_card: Mapped[CreditCard] = relationship("CreditCard", backref="transactions")

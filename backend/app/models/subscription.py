"""
Subscription model - gestione abbonamenti e pagamenti.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class SubscriptionStatus(str, enum.Enum):
    """Stato abbonamento."""

    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    UNPAID = "unpaid"
    TRIALING = "trialing"


class SubscriptionType(str, enum.Enum):
    """Tipo di abbonamento."""

    MONTHLY = "monthly"
    CREDITS_10 = "credits_10"
    CREDITS_50 = "credits_50"
    CREDITS_100 = "credits_100"


class Subscription(Base):
    """
    Modello Subscription.

    Traccia abbonamenti Stripe e acquisti crediti.
    """

    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Stripe
    stripe_subscription_id = Column(String, unique=True, nullable=True)
    stripe_customer_id = Column(String, nullable=False)
    stripe_price_id = Column(String, nullable=False)
    stripe_product_id = Column(String, nullable=True)

    # Tipo e stato
    subscription_type = Column(Enum(SubscriptionType), nullable=False)
    status = Column(Enum(SubscriptionStatus), nullable=False)

    # Crediti (per acquisti one-time)
    credits_purchased = Column(Integer, default=0)

    # Periodo
    current_period_start = Column(DateTime, nullable=True)
    current_period_end = Column(DateTime, nullable=True)

    # Cancellazione
    cancel_at_period_end = Column(Boolean, default=False)
    canceled_at = Column(DateTime, nullable=True)

    # Importo
    amount = Column(Float, nullable=True)  # In EUR/USD
    currency = Column(String, default="eur")

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="subscriptions")

    def __repr__(self):
        return f"<Subscription {self.id} - {self.subscription_type}>"

    @property
    def is_active(self) -> bool:
        """Verifica se abbonamento è attivo."""
        if self.status == SubscriptionStatus.ACTIVE:
            if self.current_period_end:
                return datetime.utcnow() < self.current_period_end
            return True
        return False

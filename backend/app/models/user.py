"""
User model - gestione utenti e autenticazione.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class UserTier(str, enum.Enum):
    """Tier di abbonamento utente."""

    FREE = "free"  # Non attivo (piattaforma solo a pagamento)
    MONTHLY = "monthly"  # Abbonamento mensile
    CREDITS = "credits"  # Acquisto crediti


class User(Base):
    """
    Modello User.

    Gestisce autenticazione, profilo e stato abbonamento.
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)

    # Stato account
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=False)

    # Subscription
    tier = Column(Enum(UserTier), default=UserTier.FREE)
    credits_remaining = Column(Integer, default=0)

    # Stripe
    stripe_customer_id = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    # Preferences
    preferred_language = Column(String, default="it")
    timezone = Column(String, default="Europe/Rome")

    # Relationships
    dream_experiences = relationship(
        "DreamExperience", back_populates="user", cascade="all, delete-orphan"
    )
    dream_journals = relationship(
        "DreamJournal", back_populates="user", cascade="all, delete-orphan"
    )
    subscriptions = relationship(
        "Subscription", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.email}>"

    @property
    def can_generate(self) -> bool:
        """Verifica se l'utente può generare esperienze."""
        if self.tier == UserTier.MONTHLY:
            return True
        elif self.tier == UserTier.CREDITS:
            return self.credits_remaining > 0
        return False

    def consume_credit(self) -> bool:
        """
        Consuma un credito se disponibile.
        Returns True se successo, False altrimenti.
        """
        if self.tier == UserTier.MONTHLY:
            return True  # Illimitato
        elif self.tier == UserTier.CREDITS and self.credits_remaining > 0:
            self.credits_remaining -= 1
            return True
        return False

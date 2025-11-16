"""
DreamJournal model - diario dei sogni degli utenti.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class DreamJournal(Base):
    """
    Modello DreamJournal.

    Permette agli utenti di registrare i sogni avuti dopo
    aver usato un'esperienza onirica, per analisi pattern.
    """

    __tablename__ = "dream_journals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    dream_experience_id = Column(
        Integer, ForeignKey("dream_experiences.id"), nullable=True
    )  # Può essere null se sogno spontaneo

    # Contenuto sogno
    title = Column(String, nullable=True)  # Titolo breve
    content = Column(Text, nullable=False)  # Descrizione sogno
    emotions = Column(JSON, nullable=True)  # ["felicità", "paura", ...]
    themes = Column(JSON, nullable=True)  # ["volo", "acqua", "persone care"]

    # Metadati
    dream_date = Column(DateTime, nullable=False)  # Data del sogno
    lucid = Column(Boolean, default=False)  # Sogno lucido?
    vividness = Column(Integer, nullable=True)  # 1-5 intensità

    # AI Analysis (future feature)
    ai_analysis = Column(JSON, nullable=True)
    """
    Esempio:
    {
        "extracted_symbols": ["cielo", "volo", "libertà"],
        "emotional_tone": "positivo",
        "recurring_elements": ["altezza"]
    }
    """

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="dream_journals")

    def __repr__(self):
        return f"<DreamJournal {self.id} - {self.title}>"

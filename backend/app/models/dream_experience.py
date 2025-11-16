"""
DreamExperience model - esperienze oniriche generate.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class ExperienceStatus(str, enum.Enum):
    """Stato della generazione."""

    PENDING = "pending"  # In coda
    GENERATING = "generating"  # In generazione
    COMPLETED = "completed"  # Completata
    FAILED = "failed"  # Fallita


class DreamExperience(Base):
    """
    Modello DreamExperience.

    Rappresenta un'esperienza onirica generata per un utente.
    Include parametri visivi, audio e metadati.
    """

    __tablename__ = "dream_experiences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Input utente
    prompt = Column(String, nullable=False)  # "Voglio sognare..."
    category = Column(String, nullable=False)  # volo, amore, etc.

    # Status generazione
    status = Column(Enum(ExperienceStatus), default=ExperienceStatus.PENDING)
    error_message = Column(String, nullable=True)

    # Parametri generati (JSON)
    visual_params = Column(JSON, nullable=True)
    """
    Esempio:
    {
        "colors": ["#87CEEB", "#F0F8FF"],
        "movement_type": "ascent",
        "intensity": 0.8,
        "scene_type": "clouds",
        "fractal_seed": 12345
    }
    """

    audio_params = Column(JSON, nullable=True)
    """
    Esempio:
    {
        "theta_hz": 6.5,
        "bpm": 48,
        "binaural_base_freq": 200,
        "layers": ["pad", "ambient", "nature"],
        "spatial_audio": true
    }
    """

    phases_config = Column(JSON, nullable=True)
    """
    Configurazione 4 fasi con timing preciso.
    """

    # File generati (URLs S3)
    video_url = Column(String, nullable=True)  # WebM/MP4
    audio_url = Column(String, nullable=True)  # MP3/WAV
    thumbnail_url = Column(String, nullable=True)  # JPG

    # Metadati
    duration_seconds = Column(Integer, default=180)  # 3 min default
    generation_time_seconds = Column(Float, nullable=True)

    # Analytics
    play_count = Column(Integer, default=0)
    last_played_at = Column(DateTime, nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5 stelle (future)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="dream_experiences")

    def __repr__(self):
        return f"<DreamExperience {self.id} - {self.category}>"

    def mark_completed(self, video_url: str, audio_url: str, generation_time: float):
        """Segna esperienza come completata."""
        self.status = ExperienceStatus.COMPLETED
        self.video_url = video_url
        self.audio_url = audio_url
        self.generation_time_seconds = generation_time
        self.completed_at = datetime.utcnow()

    def mark_failed(self, error: str):
        """Segna esperienza come fallita."""
        self.status = ExperienceStatus.FAILED
        self.error_message = error
        self.completed_at = datetime.utcnow()

    def increment_play_count(self):
        """Incrementa contatore riproduzioni."""
        self.play_count += 1
        self.last_played_at = datetime.utcnow()

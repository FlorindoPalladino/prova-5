"""
Configurazione centrale dell'applicazione DreamSeed.
Gestisce tutte le variabili d'ambiente e impostazioni globali.
"""

from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import validator


class Settings(BaseSettings):
    """Configurazione applicazione con validazione Pydantic."""

    # App Info
    APP_NAME: str = "DreamSeed"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # API
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 giorni

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",  # Vite default
        "https://dreamseed.app",
    ]

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v

    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10

    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_CACHE_TTL: int = 3600  # 1 ora

    # AI Services
    CLAUDE_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    AI_PROVIDER: str = "claude"  # "claude" | "openai"

    # Stripe
    STRIPE_API_KEY: str
    STRIPE_WEBHOOK_SECRET: str
    STRIPE_PRICE_ID_MONTHLY: str
    STRIPE_PRICE_ID_CREDITS_10: str
    STRIPE_PRICE_ID_CREDITS_50: str

    # AWS S3
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    S3_BUCKET: str = "dreamseed-media"
    S3_REGION: str = "eu-west-1"

    # Generation Limits
    MAX_GENERATION_TIME_SECONDS: int = 120
    MAX_CONCURRENT_GENERATIONS_PER_USER: int = 2
    FREE_TIER_GENERATIONS_PER_MONTH: int = 0  # 0 = solo a pagamento

    # Dream Experience Settings
    MIN_EXPERIENCE_DURATION_SECONDS: int = 120  # 2 min
    MAX_EXPERIENCE_DURATION_SECONDS: int = 300  # 5 min
    DEFAULT_EXPERIENCE_DURATION_SECONDS: int = 180  # 3 min

    # Audio Settings
    AUDIO_SAMPLE_RATE: int = 44100
    AUDIO_BIT_DEPTH: int = 16
    AUDIO_CHANNELS: int = 2  # Stereo per binaurale

    # Visual Settings
    IMAGE_WIDTH: int = 1920
    IMAGE_HEIGHT: int = 1080
    VIDEO_FPS: int = 30

    # Sentry (Monitoring)
    SENTRY_DSN: Optional[str] = None

    # Email (future)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None

    class Config:
        env_file = ".env"
        case_sensitive = True


# Istanza globale settings
settings = Settings()


# Dream Categories Configuration
DREAM_CATEGORIES = {
    "volo": {
        "name": "Volo",
        "description": "Sogni di volare, leggerezza, prospettive dall'alto",
        "theta_hz_range": (5, 7),
        "bpm_range": (45, 50),
        "primary_colors": ["#87CEEB", "#F0F8FF", "#FFB6C1"],
        "movement_type": "ascent",
        "intensity": "medium",
    },
    "amore": {
        "name": "Amore/Intimità",
        "description": "Sogni di affetto, calore, intimità emotiva",
        "theta_hz_range": (6, 8),
        "bpm_range": (50, 60),
        "primary_colors": ["#FFB6C1", "#FFD700", "#FFA07A"],
        "movement_type": "pulse",
        "intensity": "soft",
    },
    "avventura": {
        "name": "Avventura",
        "description": "Sogni di esplorazione, scoperta, viaggio",
        "theta_hz_range": (7, 10),
        "bpm_range": (55, 65),
        "primary_colors": ["#2E8B57", "#FFD700", "#8B4513"],
        "movement_type": "forward",
        "intensity": "medium-high",
    },
    "cosmico": {
        "name": "Cosmico",
        "description": "Sogni di spazio, universo, espansione mentale",
        "theta_hz_range": (4, 6),
        "bpm_range": (40, 45),
        "primary_colors": ["#8B00FF", "#0A0A0A", "#4B0082"],
        "movement_type": "radial",
        "intensity": "deep",
    },
    "natura": {
        "name": "Natura",
        "description": "Sogni di elementi naturali, calma, armonia",
        "theta_hz_range": (8, 10),
        "bpm_range": (55, 60),
        "primary_colors": ["#90EE90", "#4682B4", "#F0E68C"],
        "movement_type": "wave",
        "intensity": "soft",
    },
    "potere": {
        "name": "Potere/Trasformazione",
        "description": "Sogni di energia, rinascita, forza interiore",
        "theta_hz_range": (10, 12),
        "bpm_range": (60, 65),
        "primary_colors": ["#DC143C", "#FFA500", "#FFFFFF"],
        "movement_type": "explosion",
        "intensity": "high",
    },
    "erotico": {
        "name": "Erotico (non esplicito)",
        "description": "Sogni sensuali, tensione emotiva, intimità fisica",
        "theta_hz_range": (5, 8),
        "bpm_range": (50, 55),
        "primary_colors": ["#8B0000", "#4B0082", "#FFD700"],
        "movement_type": "spiral",
        "intensity": "medium",
        "content_warning": True,
    },
}


# Experience Phases Configuration
EXPERIENCE_PHASES = {
    "decompression": {
        "name": "Decompressione",
        "duration_ratio": 0.2,  # 20% del totale
        "frequency_type": "alpha",
        "frequency_range": (10, 12),
        "visual_intensity": 0.3,
        "audio_intensity": 0.4,
    },
    "immersion": {
        "name": "Immersione",
        "duration_ratio": 0.35,  # 35% del totale
        "frequency_type": "alpha_to_theta",
        "frequency_range": (6, 10),
        "visual_intensity": 0.7,
        "audio_intensity": 0.8,
    },
    "amplification": {
        "name": "Amplificazione",
        "duration_ratio": 0.3,  # 30% del totale
        "frequency_type": "theta_deep",
        "frequency_range": (4, 6),
        "visual_intensity": 1.0,
        "audio_intensity": 1.0,
    },
    "dissolution": {
        "name": "Dissoluzione",
        "duration_ratio": 0.15,  # 15% del totale
        "frequency_type": "fade_out",
        "frequency_range": (3, 5),
        "visual_intensity": 0.1,
        "audio_intensity": 0.2,
    },
}

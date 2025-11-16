"""
ExperienceComposer - Orchestratore principale per esperienze oniriche.

Coordina DreamAnalyzer, VisualGenerator e AudioGenerator
per creare esperienze complete pronte per il frontend.
"""

import time
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger
from sqlalchemy.orm import Session

from app.services.dream_analyzer import dream_analyzer
from app.services.visual_generator import visual_generator
from app.services.audio_generator import audio_generator
from app.models.dream_experience import DreamExperience, ExperienceStatus
from app.core.config import settings


class ExperienceComposer:
    """
    Compositore principale di esperienze oniriche.

    Workflow:
    1. Riceve prompt utente
    2. Analizza semanticamente (DreamAnalyzer)
    3. Genera parametri visivi (VisualGenerator)
    4. Genera parametri audio (AudioGenerator)
    5. Compone esperienza completa
    6. Salva nel database
    """

    async def create_experience(
        self,
        db: Session,
        user_id: int,
        prompt: str,
        duration_seconds: Optional[int] = None,
    ) -> DreamExperience:
        """
        Crea nuova esperienza onirica completa.

        Args:
            db: Sessione database
            user_id: ID utente
            prompt: Desiderio onirico (es. "voglio sognare di volare")
            duration_seconds: Durata custom (default da config)

        Returns:
            DreamExperience model salvato
        """
        start_time = time.time()
        logger.info(f"Creando esperienza per user {user_id}: {prompt}")

        # Durata
        if duration_seconds is None:
            duration_seconds = settings.DEFAULT_EXPERIENCE_DURATION_SECONDS

        # Valida durata
        duration_seconds = max(
            settings.MIN_EXPERIENCE_DURATION_SECONDS,
            min(duration_seconds, settings.MAX_EXPERIENCE_DURATION_SECONDS),
        )

        # 1. Crea record in database (status: PENDING)
        experience = DreamExperience(
            user_id=user_id,
            prompt=prompt,
            category="pending",  # Sarà aggiornato
            status=ExperienceStatus.PENDING,
            duration_seconds=duration_seconds,
        )
        db.add(experience)
        db.commit()
        db.refresh(experience)

        try:
            # 2. Aggiorna status a GENERATING
            experience.status = ExperienceStatus.GENERATING
            db.commit()

            # 3. Analizza prompt
            analysis = await dream_analyzer.analyze_prompt(prompt)

            # Aggiorna categoria
            experience.category = analysis["category"]

            # 4. Genera parametri visivi
            visual_config = visual_generator.generate_full_visual_config(
                analysis["visual_params"], duration_seconds
            )

            # 5. Genera parametri audio
            audio_config = audio_generator.generate_full_audio_config(
                analysis["audio_params"], duration_seconds
            )

            # 6. Componi esperienza completa
            full_experience = self._compose_full_experience(
                analysis, visual_config, audio_config, duration_seconds
            )

            # 7. Salva parametri nel database
            experience.visual_params = visual_config
            experience.audio_params = audio_config
            experience.phases_config = analysis["phases_config"]

            # 8. Calcola tempo di generazione
            generation_time = time.time() - start_time

            # 9. Per ora, i file verranno generati/serviti dal frontend
            # In futuro: upload su S3 di video/audio pre-renderizzati
            experience.video_url = None  # Frontend genera in real-time
            experience.audio_url = None  # Frontend genera in real-time
            experience.thumbnail_url = None  # Potrebbe essere generato

            # 10. Marca come completato
            experience.status = ExperienceStatus.COMPLETED
            experience.generation_time_seconds = generation_time
            experience.completed_at = datetime.utcnow()

            db.commit()
            db.refresh(experience)

            logger.info(
                f"Esperienza {experience.id} creata in {generation_time:.2f}s"
            )

            return experience

        except Exception as e:
            logger.error(f"Errore generazione esperienza: {e}")
            experience.mark_failed(str(e))
            db.commit()
            raise

    def _compose_full_experience(
        self,
        analysis: Dict[str, Any],
        visual_config: Dict[str, Any],
        audio_config: Dict[str, Any],
        duration_seconds: int,
    ) -> Dict[str, Any]:
        """
        Compone JSON completo per frontend.

        Questo è il payload finale che il frontend riceve
        per renderizzare l'intera esperienza.
        """
        return {
            "metadata": {
                "category": analysis["category"],
                "keywords": analysis["keywords"],
                "intensity": analysis["intensity"],
                "duration_ms": duration_seconds * 1000,
                "created_at": datetime.utcnow().isoformat(),
            },
            "phases": self._structure_phases(analysis["phases_config"], duration_seconds),
            "visuals": visual_config,
            "audio": audio_config,
            "sync": self._generate_sync_config(duration_seconds),
            "accessibility": {
                "reducedMotion": False,
                "noBinauralFallback": audio_config.get("binaural", {}).get(
                    "enabled", True
                ),
            },
        }

    def _structure_phases(
        self, phases_config: Dict, duration_seconds: int
    ) -> Dict[str, Any]:
        """
        Struttura le 4 fasi con timing preciso in millisecondi.
        """
        structured = {}
        current_ms = 0
        duration_ms = duration_seconds * 1000

        for phase_key, config in phases_config.items():
            ratio = config.get("duration_ratio", 0.25)
            phase_duration_ms = int(duration_ms * ratio)

            structured[phase_key] = {
                "start_ms": current_ms,
                "end_ms": current_ms + phase_duration_ms,
                "duration_ms": phase_duration_ms,
                "frequency_type": config.get("frequency_type", "alpha"),
                "frequency_range": config.get("frequency_range", (8, 10)),
                "visual_intensity": config.get("visual_intensity", 0.5),
                "audio_intensity": config.get("audio_intensity", 0.5),
                "transitions": self._get_phase_transitions(phase_key),
            }

            current_ms += phase_duration_ms

        return structured

    def _get_phase_transitions(self, phase_key: str) -> Dict[str, Any]:
        """Definisce transizioni specifiche per fase."""
        transitions = {
            "decompression": {
                "entry": "fade_in",
                "exit": "cross_fade",
                "easing": "easeOutCubic",
            },
            "immersion": {
                "entry": "cross_fade",
                "exit": "blend",
                "easing": "easeInOutQuad",
            },
            "amplification": {
                "entry": "blend",
                "exit": "fade_slow",
                "easing": "easeInOutSine",
            },
            "dissolution": {
                "entry": "fade_slow",
                "exit": "fade_out",
                "easing": "easeOutQuint",
            },
        }
        return transitions.get(
            phase_key, {"entry": "cut", "exit": "cut", "easing": "linear"}
        )

    def _generate_sync_config(self, duration_seconds: int) -> Dict[str, Any]:
        """
        Genera configurazione per sincronizzazione audio-video.
        """
        return {
            "enabled": True,
            "method": "requestAnimationFrame",
            "audioContext": "suspended_start",  # Utente deve interagire
            "visualClock": "audio_driven",  # Video segue audio
            "toleranceMs": 50,  # Max desync tollerato
            "corrections": {
                "autoAdjust": True,
                "skipFrames": False,
            },
        }

    async def get_experience_payload(
        self, db: Session, experience_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        Recupera payload completo per frontend da esperienza salvata.

        Args:
            db: Sessione database
            experience_id: ID esperienza

        Returns:
            JSON completo per rendering o None se non trovata
        """
        experience = db.query(DreamExperience).filter_by(id=experience_id).first()

        if not experience:
            return None

        if experience.status != ExperienceStatus.COMPLETED:
            return None

        # Ricostruisci payload completo
        payload = {
            "id": experience.id,
            "metadata": {
                "category": experience.category,
                "prompt": experience.prompt,
                "duration_ms": experience.duration_seconds * 1000,
                "created_at": experience.created_at.isoformat(),
            },
            "phases": experience.phases_config,
            "visuals": experience.visual_params,
            "audio": experience.audio_params,
            "sync": self._generate_sync_config(experience.duration_seconds),
        }

        # Incrementa play count
        experience.increment_play_count()
        db.commit()

        return payload


# Singleton
experience_composer = ExperienceComposer()

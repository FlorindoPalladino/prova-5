"""
DreamAnalyzer - Servizio di analisi semantica dei prompt onirici.

Utilizza NLP e AI per interpretare il desiderio dell'utente
e generare parametri appropriati per l'esperienza onirica.
"""

import json
from typing import Dict, Any, Optional
import anthropic
import openai
from loguru import logger

from app.core.config import settings, DREAM_CATEGORIES


class DreamAnalyzer:
    """
    Analizzatore semantico di prompt onirici.

    Determina:
    - Categoria onirica (volo, amore, cosmico, etc.)
    - Intensità emotiva
    - Parole chiave per generazione visiva
    - Parametri audio specifici
    """

    def __init__(self):
        """Inizializza i client AI."""
        self.ai_provider = settings.AI_PROVIDER

        if self.ai_provider == "claude" and settings.CLAUDE_API_KEY:
            self.claude_client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)
        else:
            self.claude_client = None

        if settings.OPENAI_API_KEY:
            self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.openai_client = None

        # Sistema di fallback con keywords
        self.keyword_map = self._build_keyword_map()

    def _build_keyword_map(self) -> Dict[str, list]:
        """
        Costruisce mappa keyword → categoria per fallback senza AI.
        """
        return {
            "volo": [
                "volare",
                "volo",
                "cielo",
                "nuvole",
                "ali",
                "leggerezza",
                "alto",
                "librarsi",
                "uccello",
                "planare",
            ],
            "amore": [
                "amore",
                "amare",
                "affetto",
                "calore",
                "abbraccio",
                "persona",
                "compagno",
                "partner",
                "intimità",
                "vicino",
            ],
            "avventura": [
                "avventura",
                "esplorare",
                "scoprire",
                "viaggio",
                "sentiero",
                "mistero",
                "foresta",
                "montagna",
                "ignoto",
            ],
            "cosmico": [
                "spazio",
                "stelle",
                "universo",
                "galassia",
                "pianeti",
                "infinito",
                "cosmo",
                "nebulosa",
                "nero",
                "espansione",
            ],
            "natura": [
                "natura",
                "mare",
                "oceano",
                "fiume",
                "albero",
                "prato",
                "fiore",
                "tranquillo",
                "sereno",
                "verde",
            ],
            "potere": [
                "potere",
                "forza",
                "energia",
                "fuoco",
                "luce",
                "trasformazione",
                "rinascita",
                "coraggio",
                "invincibile",
            ],
            "erotico": [
                "erotico",
                "sensuale",
                "passione",
                "desiderio",
                "pelle",
                "toccare",
                "carezza",
                "intimo",
                "seduzione",
                "bacio",
            ],
        }

    async def analyze_prompt(self, prompt: str) -> Dict[str, Any]:
        """
        Analizza il prompt dell'utente e restituisce parametri completi.

        Args:
            prompt: Il desiderio onirico dell'utente (es. "voglio sognare di volare")

        Returns:
            Dict con categoria, parametri visivi, parametri audio
        """
        logger.info(f"Analizzando prompt: {prompt}")

        # 1. Determina categoria principale
        category = await self._determine_category(prompt)

        # 2. Estrai keywords specifiche
        keywords = await self._extract_keywords(prompt)

        # 3. Calcola intensità emotiva
        intensity = self._calculate_intensity(prompt)

        # 4. Genera parametri visivi
        visual_params = self._generate_visual_params(category, keywords, intensity)

        # 5. Genera parametri audio
        audio_params = self._generate_audio_params(category, intensity)

        # 6. Configura le 4 fasi
        phases = self._configure_phases(category, intensity)

        result = {
            "category": category,
            "keywords": keywords,
            "intensity": intensity,
            "visual_params": visual_params,
            "audio_params": audio_params,
            "phases_config": phases,
            "original_prompt": prompt,
        }

        logger.info(f"Analisi completata: {category} (intensità: {intensity})")
        return result

    async def _determine_category(self, prompt: str) -> str:
        """
        Determina la categoria onirica dal prompt.
        Usa AI se disponibile, altrimenti keyword matching.
        """
        # Prova con AI
        if self.claude_client:
            return await self._determine_category_ai(prompt)

        # Fallback: keyword matching
        return self._determine_category_keywords(prompt)

    async def _determine_category_ai(self, prompt: str) -> str:
        """Usa Claude per determinare categoria."""
        try:
            system_prompt = """Sei un esperto analizzatore di sogni.
Devi classificare il desiderio onirico dell'utente in UNA di queste categorie:
- volo (sogni di volare, leggerezza, altezza)
- amore (sogni di affetto, intimità emotiva, persone care)
- avventura (sogni di esplorazione, viaggio, scoperta)
- cosmico (sogni di spazio, universo, espansione)
- natura (sogni di elementi naturali, tranquillità)
- potere (sogni di forza, trasformazione, energia)
- erotico (sogni sensuali, intimità fisica)

Rispondi SOLO con il nome della categoria, una sola parola."""

            message = self.claude_client.messages.create(
                model="claude-3-haiku-20240307",  # Haiku per velocità
                max_tokens=20,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": f"Desiderio: {prompt}"}
                ],
            )

            category = message.content[0].text.strip().lower()

            if category in DREAM_CATEGORIES:
                return category
            else:
                return self._determine_category_keywords(prompt)

        except Exception as e:
            logger.error(f"Errore AI categorizzazione: {e}")
            return self._determine_category_keywords(prompt)

    def _determine_category_keywords(self, prompt: str) -> str:
        """Fallback: determina categoria via keyword matching."""
        prompt_lower = prompt.lower()

        scores = {}
        for category, keywords in self.keyword_map.items():
            score = sum(1 for kw in keywords if kw in prompt_lower)
            scores[category] = score

        # Categoria con punteggio maggiore
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)

        # Default se nessun match
        return "natura"  # Più neutrale

    async def _extract_keywords(self, prompt: str) -> list:
        """
        Estrae keywords rilevanti per personalizzare l'esperienza.
        """
        # Lista base keywords rilevanti
        relevant_words = []

        # Estrai parole significative
        words = prompt.lower().split()
        for word in words:
            # Rimuovi stop words comuni
            if len(word) > 3 and word not in [
                "voglio",
                "sognare",
                "vorrei",
                "desidero",
                "sogno",
            ]:
                relevant_words.append(word)

        return relevant_words[:10]  # Max 10 keywords

    def _calculate_intensity(self, prompt: str) -> float:
        """
        Calcola intensità emotiva del desiderio (0.0 - 1.0).
        Basato su modificatori linguistici.
        """
        base_intensity = 0.5  # Default medio

        # Intensificatori
        intensifiers = [
            "molto",
            "tantissimo",
            "intenso",
            "forte",
            "profondo",
            "vivido",
            "potente",
            "estremo",
        ]

        # Diminuenti
        softeners = [
            "leggermente",
            "dolcemente",
            "piano",
            "calmo",
            "tranquillo",
            "sereno",
            "morbido",
        ]

        prompt_lower = prompt.lower()

        for word in intensifiers:
            if word in prompt_lower:
                base_intensity += 0.1

        for word in softeners:
            if word in prompt_lower:
                base_intensity -= 0.1

        return max(0.1, min(1.0, base_intensity))

    def _generate_visual_params(
        self, category: str, keywords: list, intensity: float
    ) -> Dict[str, Any]:
        """
        Genera parametri per rendering visivo.
        """
        cat_config = DREAM_CATEGORIES.get(category, DREAM_CATEGORIES["natura"])

        # Base colors dalla configurazione
        colors = cat_config["primary_colors"]

        # Movimento
        movement = cat_config["movement_type"]

        # Calcola parametri procedurali
        params = {
            "colors": colors,
            "movement_type": movement,
            "intensity": intensity,
            "scene_keywords": keywords,
            "fractal_seed": hash(str(keywords)) % 999999,
            "particle_count": int(100 + intensity * 400),  # 100-500 particelle
            "blur_amount": 0.3 - intensity * 0.2,  # Più intenso = meno blur
            "glow_intensity": 0.5 + intensity * 0.5,
            "rotation_speed": 0.01 + intensity * 0.02,
            "wave_frequency": 0.5 + intensity * 1.5,
        }

        return params

    def _generate_audio_params(
        self, category: str, intensity: float
    ) -> Dict[str, Any]:
        """
        Genera parametri per sintesi audio binaurale.
        """
        cat_config = DREAM_CATEGORIES.get(category, DREAM_CATEGORIES["natura"])

        theta_range = cat_config["theta_hz_range"]
        bpm_range = cat_config["bpm_range"]

        # Calcola frequenza theta basata su intensità
        theta_hz = theta_range[0] + (theta_range[1] - theta_range[0]) * intensity

        # BPM
        bpm = bpm_range[0] + (bpm_range[1] - bpm_range[0]) * intensity

        params = {
            "theta_hz": round(theta_hz, 2),
            "bpm": int(bpm),
            "binaural_base_freq": 200,  # Hz base
            "binaural_diff": theta_hz,  # Differenza per binaurale
            "layers": self._get_audio_layers(category),
            "spatial_audio": True,
            "master_volume": 0.7 + intensity * 0.2,
            "reverb_amount": 0.6 - intensity * 0.3,  # Meno riverbero se intenso
            "pad_attack": 2.0 - intensity * 1.0,  # Attacco più veloce se intenso
            "fade_in_seconds": 3.0,
            "fade_out_seconds": 5.0,
        }

        return params

    def _get_audio_layers(self, category: str) -> list:
        """Determina i layer audio per categoria."""
        layers_map = {
            "volo": ["wind", "pad_ethereal", "harps_distant"],
            "amore": ["pad_warm", "piano_soft", "heartbeat_subtle"],
            "avventura": ["forest_ambient", "percussion_light", "strings"],
            "cosmico": ["drone_deep", "stars_shimmer", "void_ambience"],
            "natura": ["water_flow", "birds_distant", "leaves_rustle"],
            "potere": ["drums_tribal", "fire_crackle", "chant_distant"],
            "erotico": ["bass_warm", "whisper_breath", "silk_rustle"],
        }
        return layers_map.get(category, ["pad_neutral", "ambient_generic"])

    def _configure_phases(self, category: str, intensity: float) -> Dict[str, Any]:
        """
        Configura le 4 fasi dell'esperienza onirica.
        Personalizza timing e transizioni.
        """
        from app.core.config import EXPERIENCE_PHASES

        phases = {}

        for phase_key, phase_config in EXPERIENCE_PHASES.items():
            phase_data = phase_config.copy()

            # Adatta frequenze alla categoria
            if phase_key == "amplification":
                cat_config = DREAM_CATEGORIES.get(category, DREAM_CATEGORIES["natura"])
                phase_data["frequency_range"] = cat_config["theta_hz_range"]

            # Adatta intensità
            phase_data["visual_intensity"] *= intensity
            phase_data["audio_intensity"] *= intensity

            phases[phase_key] = phase_data

        return phases


# Singleton instance
dream_analyzer = DreamAnalyzer()

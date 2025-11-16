"""
AudioGenerator - Generatore di audio binaurale e paesaggi sonori.

Crea configurazioni per sintesi audio nel frontend con Web Audio API.
Include frequenze binaurali per induzione stati mentali.
"""

import math
from typing import Dict, Any, List
from loguru import logger


class AudioGenerator:
    """
    Genera parametri audio per esperienze oniriche.

    Include:
    - Frequenze binaurali (induzione Theta/Alpha)
    - Layer ambientali
    - Droni e pad
    - Configurazioni per Web Audio API / Tone.js
    """

    def __init__(self):
        """Inizializza generatore audio."""
        self.sound_library = self._load_sound_library()

    def _load_sound_library(self) -> Dict[str, Dict]:
        """
        Libreria di suoni/sample/configurazioni.
        Ogni entry è una configurazione per sintesi o sample.
        """
        return {
            # Pad sintetici
            "pad_ethereal": {
                "type": "synth",
                "oscillator": "sine",
                "envelope": {"attack": 3.0, "decay": 1.0, "sustain": 0.8, "release": 5.0},
                "filter": {"type": "lowpass", "frequency": 2000, "Q": 1},
                "detune": 10,
            },
            "pad_warm": {
                "type": "synth",
                "oscillator": "triangle",
                "envelope": {"attack": 2.5, "decay": 0.5, "sustain": 0.9, "release": 4.0},
                "filter": {"type": "lowpass", "frequency": 1500, "Q": 0.5},
            },
            "pad_neutral": {
                "type": "synth",
                "oscillator": "sine",
                "envelope": {"attack": 2.0, "decay": 1.0, "sustain": 0.7, "release": 3.0},
            },
            # Droni
            "drone_deep": {
                "type": "drone",
                "baseFrequency": 55,  # A1
                "harmonics": [1, 2, 3],
                "harmonicAmplitudes": [1.0, 0.3, 0.1],
                "modulation": {"type": "sine", "frequency": 0.05, "depth": 5},
            },
            # Ambienti naturali
            "wind": {
                "type": "noise",
                "noiseType": "pink",
                "filter": {"type": "bandpass", "frequency": 800, "Q": 2},
                "volume": -20,
            },
            "water_flow": {
                "type": "noise",
                "noiseType": "white",
                "filter": {"type": "lowpass", "frequency": 4000},
                "modulation": {"type": "sine", "frequency": 0.3, "depth": 500},
                "volume": -15,
            },
            "forest_ambient": {
                "type": "layered_noise",
                "layers": ["wind", "birds_distant"],
                "volumes": [-25, -30],
            },
            # Percussioni soft
            "heartbeat_subtle": {
                "type": "pulse",
                "frequency": 1.0,  # BPM / 60
                "attack": 0.05,
                "decay": 0.3,
                "baseFrequency": 80,
                "volume": -30,
            },
            "percussion_light": {
                "type": "percussion",
                "samples": ["soft_kick", "brush"],
                "pattern": "sparse",
                "volume": -25,
            },
            # Melodici
            "harps_distant": {
                "type": "pluck",
                "dampening": 0.9,
                "resonance": 0.3,
                "notes": ["C4", "E4", "G4", "C5"],
                "interval": 8000,  # ms tra note
                "volume": -20,
            },
            "piano_soft": {
                "type": "piano",
                "velocity": 0.3,
                "notes": ["C3", "G3", "E4"],
                "pattern": "arpeggiate",
                "interval": 5000,
                "volume": -18,
            },
            # Speciali
            "stars_shimmer": {
                "type": "granular",
                "grainSize": 0.1,
                "overlap": 0.5,
                "pitch": 2000,
                "pitchVariation": 500,
                "volume": -25,
            },
            "void_ambience": {
                "type": "reverb_feedback",
                "roomSize": 0.95,
                "dampening": 0.1,
                "volume": -20,
            },
            "whisper_breath": {
                "type": "filtered_noise",
                "noiseType": "pink",
                "filter": {"type": "bandpass", "frequency": 1200, "Q": 5},
                "envelope": {"attack": 0.5, "decay": 2.0, "sustain": 0, "release": 1.0},
                "trigger": "random",
                "triggerInterval": 10000,
                "volume": -35,
            },
            "silk_rustle": {
                "type": "filtered_noise",
                "noiseType": "white",
                "filter": {"type": "highpass", "frequency": 3000},
                "volume": -30,
            },
            # Generic
            "ambient_generic": {
                "type": "noise",
                "noiseType": "pink",
                "filter": {"type": "lowpass", "frequency": 1000},
                "volume": -25,
            },
        }

    def generate_full_audio_config(
        self, params: Dict[str, Any], duration_seconds: int
    ) -> Dict[str, Any]:
        """
        Genera configurazione audio completa per Web Audio API.

        Args:
            params: Parametri dal DreamAnalyzer
            duration_seconds: Durata totale

        Returns:
            Config JSON per sintesi audio frontend
        """
        theta_hz = params.get("theta_hz", 6.0)
        bpm = params.get("bpm", 50)
        layers = params.get("layers", ["pad_neutral", "ambient_generic"])
        master_volume = params.get("master_volume", 0.8)

        config = {
            # Binaural beats core
            "binaural": self._generate_binaural_config(theta_hz, params),
            # Sound layers
            "layers": self._generate_layers_config(layers, bpm, master_volume),
            # Master bus
            "master": {
                "volume": master_volume,
                "limiter": {"threshold": -1, "ratio": 10},
                "compressor": {
                    "threshold": -24,
                    "ratio": 4,
                    "attack": 0.003,
                    "release": 0.25,
                },
            },
            # Effects bus
            "effects": self._generate_effects_config(params),
            # Timeline
            "timeline": self._generate_audio_timeline(
                params.get("phases_config", {}), duration_seconds
            ),
            # Global settings
            "settings": {
                "sampleRate": 44100,
                "bufferSize": 2048,
                "fadeInSeconds": params.get("fade_in_seconds", 3.0),
                "fadeOutSeconds": params.get("fade_out_seconds", 5.0),
                "duration": duration_seconds,
            },
        }

        logger.info(f"Generata config audio: {theta_hz}Hz theta, {bpm} BPM")
        return config

    def _generate_binaural_config(
        self, theta_hz: float, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Genera configurazione battiti binaurali.

        I battiti binaurali si creano quando due frequenze leggermente
        diverse vengono inviate a orecchie separate. Il cervello
        percepisce la differenza come "battito" alla frequenza target.
        """
        base_freq = params.get("binaural_base_freq", 200)

        return {
            "enabled": True,
            "carrier": {
                # Frequenza di base (inviata a entrambe le orecchie con offset)
                "frequency": base_freq,
                "type": "sine",
                "volume": -15,  # dB, sottofondo
            },
            "beat": {
                # Frequenza target (differenza tra orecchie)
                "frequency": theta_hz,
                "type": "binaural",  # Frontend gestisce split L/R
            },
            "leftEar": {
                "frequency": base_freq,
            },
            "rightEar": {
                "frequency": base_freq + theta_hz,
            },
            "modulation": {
                # Modulazione lenta della frequenza per varietà
                "enabled": True,
                "type": "sine",
                "frequency": 0.02,  # Molto lento
                "depth": 0.5,  # +/- 0.5 Hz
            },
            "crossfade": {
                # Transizione graduale tra fasi Alpha → Theta
                "enabled": True,
                "phases": self._generate_binaural_phases(theta_hz, params),
            },
        }

    def _generate_binaural_phases(
        self, target_theta: float, params: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Genera transizioni frequenza per le 4 fasi."""
        phases = []

        # Fase 1: Decompressione - Alpha (10-12 Hz)
        phases.append(
            {
                "phase": "decompression",
                "startFrequency": 12.0,
                "endFrequency": 10.0,
                "transitionType": "linear",
            }
        )

        # Fase 2: Immersione - Alpha to Theta (10 → target)
        phases.append(
            {
                "phase": "immersion",
                "startFrequency": 10.0,
                "endFrequency": target_theta + 2,  # Avvicina al target
                "transitionType": "exponential",
            }
        )

        # Fase 3: Amplificazione - Theta profondo
        phases.append(
            {
                "phase": "amplification",
                "startFrequency": target_theta + 2,
                "endFrequency": target_theta,
                "transitionType": "sine_ease",
            }
        )

        # Fase 4: Dissoluzione - Fade out
        phases.append(
            {
                "phase": "dissolution",
                "startFrequency": target_theta,
                "endFrequency": target_theta - 1,
                "fadeOut": True,
                "transitionType": "linear",
            }
        )

        return phases

    def _generate_layers_config(
        self, layers: List[str], bpm: int, master_volume: float
    ) -> List[Dict[str, Any]]:
        """Genera configurazione per ogni layer sonoro."""
        layer_configs = []

        for layer_name in layers:
            if layer_name in self.sound_library:
                config = self.sound_library[layer_name].copy()
                config["name"] = layer_name

                # Adatta BPM se ritmico
                if config.get("type") == "pulse":
                    config["frequency"] = bpm / 60.0

                if config.get("type") == "percussion":
                    config["bpm"] = bpm

                # Scala volume relativo al master
                if "volume" in config:
                    config["volume"] = config["volume"] + (master_volume - 0.8) * 10

                layer_configs.append(config)

        return layer_configs

    def _generate_effects_config(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Genera effetti audio globali."""
        reverb = params.get("reverb_amount", 0.5)

        return {
            "reverb": {
                "enabled": True,
                "roomSize": 0.5 + reverb * 0.4,
                "dampening": 0.3,
                "wetDry": reverb,
            },
            "delay": {
                "enabled": True,
                "time": 0.3,
                "feedback": 0.2,
                "wetDry": 0.1,
            },
            "spatializer": {
                "enabled": params.get("spatial_audio", True),
                "type": "ambisonic",
                "roomSize": "large",
            },
            "eq": {
                "low": {"gain": 0, "frequency": 100},
                "mid": {"gain": -2, "frequency": 1000},
                "high": {"gain": -3, "frequency": 8000},
            },
        }

    def _generate_audio_timeline(
        self, phases_config: Dict, duration_seconds: int
    ) -> Dict[str, Any]:
        """Genera timeline audio con automazioni."""
        timeline = {
            "duration": duration_seconds * 1000,  # ms
            "automations": [],
        }

        # Automazione volume generale
        timeline["automations"].append(
            {
                "parameter": "master.volume",
                "keyframes": [
                    {"time": 0, "value": 0},  # Fade in
                    {"time": 3000, "value": 0.8},  # Full volume
                    {
                        "time": (duration_seconds - 5) * 1000,
                        "value": 0.8,
                    },  # Start fade out
                    {"time": duration_seconds * 1000, "value": 0},  # End
                ],
            }
        )

        # Automazione intensità per fasi
        if phases_config:
            intensity_keyframes = []
            current_ms = 0

            for phase_name, config in phases_config.items():
                ratio = config.get("duration_ratio", 0.25)
                phase_duration = int(duration_seconds * ratio * 1000)
                audio_intensity = config.get("audio_intensity", 0.5)

                intensity_keyframes.append(
                    {"time": current_ms, "value": audio_intensity}
                )
                current_ms += phase_duration

            timeline["automations"].append(
                {"parameter": "layers.intensity", "keyframes": intensity_keyframes}
            )

        return timeline

    def generate_isochronic_tones(self, theta_hz: float) -> Dict[str, Any]:
        """
        Genera toni isocronici come alternativa ai binaurali.
        Utili per chi non usa cuffie.
        """
        return {
            "enabled": False,  # Attivare se no cuffie
            "frequency": theta_hz,
            "pulseShape": "sine",
            "pulseWidth": 0.5,
            "baseFrequency": 400,  # Hz del tono
            "volume": -20,
        }


# Singleton
audio_generator = AudioGenerator()

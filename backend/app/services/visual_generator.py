"""
VisualGenerator - Generatore di parametri visivi per esperienze oniriche.

Crea configurazioni dettagliate per rendering WebGL/Three.js.
"""

import random
import math
from typing import Dict, Any, List
from loguru import logger


class VisualGenerator:
    """
    Genera parametri dettagliati per il rendering visivo.

    Output: JSON con tutti i parametri per Three.js/WebGL frontend.
    """

    def __init__(self):
        """Inizializza configurazioni base."""
        self.scene_templates = self._load_scene_templates()

    def _load_scene_templates(self) -> Dict[str, Dict]:
        """
        Template di scene pre-configurate per ogni tipo di movimento.
        """
        return {
            "ascent": {
                "camera_movement": "vertical_rise",
                "particle_system": "clouds_upward",
                "background": "gradient_sky",
                "main_elements": ["cloud_layers", "light_rays", "distant_horizon"],
            },
            "pulse": {
                "camera_movement": "gentle_zoom",
                "particle_system": "warm_particles",
                "background": "soft_gradient",
                "main_elements": ["light_orbs", "flowing_fabric", "bokeh_lights"],
            },
            "forward": {
                "camera_movement": "dolly_forward",
                "particle_system": "trail_particles",
                "background": "depth_fog",
                "main_elements": ["path_elements", "doorways", "forest_canopy"],
            },
            "radial": {
                "camera_movement": "slow_rotate",
                "particle_system": "stardust",
                "background": "deep_space",
                "main_elements": ["nebula_clouds", "star_clusters", "cosmic_web"],
            },
            "wave": {
                "camera_movement": "sine_oscillation",
                "particle_system": "water_particles",
                "background": "nature_gradient",
                "main_elements": ["wave_forms", "leaf_particles", "light_ripples"],
            },
            "explosion": {
                "camera_movement": "breath_pulse",
                "particle_system": "energy_burst",
                "background": "dynamic_gradient",
                "main_elements": ["fire_particles", "light_beams", "geometric_forms"],
            },
            "spiral": {
                "camera_movement": "slow_spiral",
                "particle_system": "smoke_wisps",
                "background": "dark_gradient",
                "main_elements": ["silk_flows", "shadow_forms", "glow_points"],
            },
        }

    def generate_full_visual_config(
        self, params: Dict[str, Any], duration_seconds: int
    ) -> Dict[str, Any]:
        """
        Genera configurazione visiva completa per il frontend.

        Args:
            params: Parametri dal DreamAnalyzer
            duration_seconds: Durata totale esperienza

        Returns:
            Config JSON completa per Three.js
        """
        movement_type = params.get("movement_type", "wave")
        intensity = params.get("intensity", 0.5)
        colors = params.get("colors", ["#87CEEB", "#F0F8FF"])

        template = self.scene_templates.get(movement_type, self.scene_templates["wave"])

        config = {
            # Rendering base
            "renderer": {
                "antialias": True,
                "alpha": True,
                "pixelRatio": "min(window.devicePixelRatio, 2)",
                "toneMapping": "ACESFilmicToneMapping",
                "toneMappingExposure": 1.0 + intensity * 0.5,
            },
            # Camera
            "camera": {
                "fov": 75,
                "near": 0.1,
                "far": 1000,
                "position": {"x": 0, "y": 0, "z": 5},
                "movement": self._generate_camera_movement(
                    template["camera_movement"], duration_seconds, intensity
                ),
            },
            # Lighting
            "lighting": self._generate_lighting(colors, intensity),
            # Background
            "background": self._generate_background(
                template["background"], colors, intensity
            ),
            # Particles
            "particles": self._generate_particle_system(
                template["particle_system"],
                params.get("particle_count", 300),
                colors,
                intensity,
            ),
            # Scene elements
            "scene_elements": self._generate_scene_elements(
                template["main_elements"], colors, intensity
            ),
            # Post-processing
            "postProcessing": self._generate_post_processing(
                params.get("blur_amount", 0.2),
                params.get("glow_intensity", 0.7),
                intensity,
            ),
            # Animation parameters
            "animation": {
                "duration": duration_seconds * 1000,  # ms
                "easing": "easeInOutSine",
                "loop": False,
                "fractalSeed": params.get("fractal_seed", 12345),
            },
            # Phases timing
            "phases": self._generate_phases_timeline(
                params.get("phases_config", {}), duration_seconds
            ),
        }

        logger.info(f"Generata config visiva per {movement_type}")
        return config

    def _generate_camera_movement(
        self, movement_type: str, duration: int, intensity: float
    ) -> Dict[str, Any]:
        """Genera animazione camera."""
        movements = {
            "vertical_rise": {
                "type": "linear",
                "keyframes": [
                    {"time": 0, "position": {"y": 0}},
                    {"time": 0.5, "position": {"y": 10 * intensity}},
                    {"time": 1.0, "position": {"y": 20 * intensity}},
                ],
                "lookAt": {"x": 0, "y": 0, "z": 0},
            },
            "gentle_zoom": {
                "type": "sine",
                "amplitude": 0.5 * intensity,
                "frequency": 0.1,
                "axis": "z",
            },
            "dolly_forward": {
                "type": "linear",
                "keyframes": [
                    {"time": 0, "position": {"z": 5}},
                    {"time": 1.0, "position": {"z": -20 * intensity}},
                ],
            },
            "slow_rotate": {
                "type": "rotate",
                "axis": {"x": 0, "y": 1, "z": 0},
                "speed": 0.01 * intensity,
            },
            "sine_oscillation": {
                "type": "sine",
                "amplitude": 1.0 * intensity,
                "frequency": 0.2,
                "axis": "y",
            },
            "breath_pulse": {
                "type": "sine",
                "amplitude": 0.3 * intensity,
                "frequency": 0.15,
                "axis": "z",
            },
            "slow_spiral": {
                "type": "spiral",
                "radius": 2.0,
                "verticalSpeed": 0.05 * intensity,
                "angularSpeed": 0.02,
            },
        }

        return movements.get(movement_type, movements["sine_oscillation"])

    def _generate_lighting(
        self, colors: List[str], intensity: float
    ) -> Dict[str, Any]:
        """Genera setup illuminazione."""
        return {
            "ambient": {
                "color": colors[0],
                "intensity": 0.3 + intensity * 0.3,
            },
            "directional": {
                "color": "#ffffff",
                "intensity": 0.5 * intensity,
                "position": {"x": 5, "y": 10, "z": 7},
            },
            "point_lights": [
                {
                    "color": colors[1] if len(colors) > 1 else colors[0],
                    "intensity": 0.8 * intensity,
                    "distance": 100,
                    "decay": 2,
                    "position": {"x": -5, "y": 3, "z": 2},
                }
            ],
        }

    def _generate_background(
        self, bg_type: str, colors: List[str], intensity: float
    ) -> Dict[str, Any]:
        """Genera background."""
        backgrounds = {
            "gradient_sky": {
                "type": "gradient",
                "colorTop": colors[0],
                "colorBottom": colors[1] if len(colors) > 1 else "#000000",
                "animated": True,
                "speed": 0.001,
            },
            "soft_gradient": {
                "type": "radial_gradient",
                "colorCenter": colors[0],
                "colorEdge": "#0a0a0a",
                "animated": True,
            },
            "depth_fog": {
                "type": "fog",
                "color": colors[0],
                "near": 1,
                "far": 50,
            },
            "deep_space": {
                "type": "solid",
                "color": "#000005",
                "stars": True,
                "starCount": int(1000 * intensity),
            },
            "nature_gradient": {
                "type": "gradient",
                "colorTop": colors[0],
                "colorBottom": colors[1] if len(colors) > 1 else colors[0],
                "animated": False,
            },
            "dynamic_gradient": {
                "type": "animated_gradient",
                "colors": colors,
                "transitionSpeed": 0.005 * intensity,
            },
            "dark_gradient": {
                "type": "vignette",
                "color": colors[0],
                "strength": 0.8,
            },
        }

        return backgrounds.get(bg_type, backgrounds["soft_gradient"])

    def _generate_particle_system(
        self, system_type: str, count: int, colors: List[str], intensity: float
    ) -> Dict[str, Any]:
        """Genera sistema particellare."""
        base_config = {
            "count": count,
            "size": 0.02 + intensity * 0.03,
            "opacity": 0.6 + intensity * 0.3,
            "colors": colors,
            "blending": "AdditiveBlending",
        }

        specific_configs = {
            "clouds_upward": {
                **base_config,
                "movement": "upward_drift",
                "speed": 0.5 * intensity,
                "spread": 20,
                "shape": "cloud",
            },
            "warm_particles": {
                **base_config,
                "movement": "brownian",
                "speed": 0.1,
                "spread": 10,
                "shape": "sphere",
            },
            "trail_particles": {
                **base_config,
                "movement": "directional",
                "direction": {"x": 0, "y": 0, "z": -1},
                "speed": 2.0 * intensity,
                "trails": True,
            },
            "stardust": {
                **base_config,
                "movement": "orbital",
                "speed": 0.02,
                "spread": 100,
                "twinkle": True,
            },
            "water_particles": {
                **base_config,
                "movement": "sine_wave",
                "amplitude": 0.5,
                "frequency": 0.3,
            },
            "energy_burst": {
                **base_config,
                "movement": "radial_burst",
                "speed": 3.0 * intensity,
                "repeat": True,
                "repeatInterval": 5000,
            },
            "smoke_wisps": {
                **base_config,
                "movement": "spiral_up",
                "speed": 0.3,
                "opacity": 0.4,
                "size": 0.05,
            },
        }

        return specific_configs.get(system_type, specific_configs["warm_particles"])

    def _generate_scene_elements(
        self, elements: List[str], colors: List[str], intensity: float
    ) -> List[Dict[str, Any]]:
        """Genera elementi 3D della scena."""
        element_configs = []

        for element in elements:
            config = self._get_element_config(element, colors, intensity)
            if config:
                element_configs.append(config)

        return element_configs

    def _get_element_config(
        self, element_type: str, colors: List[str], intensity: float
    ) -> Dict[str, Any]:
        """Configurazione singolo elemento."""
        configs = {
            "cloud_layers": {
                "type": "cloud",
                "count": 5,
                "opacity": 0.3,
                "scale": 10,
            },
            "light_rays": {
                "type": "volumetric_light",
                "color": colors[0],
                "intensity": intensity,
            },
            "light_orbs": {
                "type": "glowing_sphere",
                "count": 3,
                "colors": colors,
                "pulse": True,
            },
            "flowing_fabric": {
                "type": "cloth_simulation",
                "color": colors[0],
                "windStrength": intensity,
            },
            "path_elements": {
                "type": "procedural_path",
                "width": 2,
                "curvature": 0.3,
            },
            "nebula_clouds": {
                "type": "volumetric_cloud",
                "colors": colors,
                "density": intensity,
            },
            "star_clusters": {
                "type": "instanced_stars",
                "count": 500,
                "brightness": intensity,
            },
            "wave_forms": {
                "type": "animated_plane",
                "waveAmplitude": intensity,
                "waveFrequency": 2.0,
            },
            "fire_particles": {
                "type": "fire_shader",
                "intensity": intensity,
                "color": "#ff6600",
            },
            "silk_flows": {
                "type": "ribbon",
                "color": colors[0],
                "segments": 50,
                "flowSpeed": 0.5,
            },
            "shadow_forms": {
                "type": "soft_shadows",
                "opacity": 0.7,
                "blur": 5,
            },
        }

        return configs.get(element_type, None)

    def _generate_post_processing(
        self, blur: float, glow: float, intensity: float
    ) -> Dict[str, Any]:
        """Genera effetti post-processing."""
        return {
            "bloom": {
                "enabled": True,
                "strength": glow,
                "radius": 0.5,
                "threshold": 0.8 - intensity * 0.3,
            },
            "bokeh": {
                "enabled": blur > 0.1,
                "focus": 5.0,
                "aperture": blur * 10,
                "maxblur": blur,
            },
            "vignette": {
                "enabled": True,
                "offset": 1.0,
                "darkness": 1.2 - intensity * 0.5,
            },
            "filmGrain": {
                "enabled": True,
                "intensity": 0.05,
                "animated": True,
            },
            "chromaticAberration": {
                "enabled": intensity > 0.7,
                "offset": 0.001 * intensity,
            },
        }

    def _generate_phases_timeline(
        self, phases_config: Dict, duration_seconds: int
    ) -> Dict[str, Any]:
        """Genera timeline delle 4 fasi."""
        if not phases_config:
            # Default phases
            return {
                "decompression": {"start": 0, "end": 0.2},
                "immersion": {"start": 0.2, "end": 0.55},
                "amplification": {"start": 0.55, "end": 0.85},
                "dissolution": {"start": 0.85, "end": 1.0},
            }

        timeline = {}
        current_time = 0

        for phase_name, config in phases_config.items():
            ratio = config.get("duration_ratio", 0.25)
            timeline[phase_name] = {
                "start": current_time,
                "end": current_time + ratio,
                "visual_intensity": config.get("visual_intensity", 0.5),
                "frequency_type": config.get("frequency_type", "alpha"),
            }
            current_time += ratio

        return timeline


# Singleton
visual_generator = VisualGenerator()

"""
llm_client.py — Wrapper para la API de Gemini usando el SDK google-genai (v1+).

Cambios respecto a la versión anterior:
  - Migrado de google-generativeai (deprecated) a google-genai
  - generate_json() usa response_mime_type='application/json' → JSON garantizado, sin truncado
  - max_output_tokens=8192 para cursos largos
  - Soporte de generación de imágenes con Imagen 3 / gemini-2.0-flash-preview
"""

import os
import re
import json
import base64
import logging

logger = logging.getLogger(__name__)


class LLMClient:
    """Cliente unificado para Gemini (texto + imágenes)."""

    def __init__(self):
        api_key   = os.getenv("GEMINI_API_KEY", "").strip()
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

        if not api_key or api_key.startswith("AIzaSy..."):
            self.available       = False
            self.image_available = False
            self.error_msg       = (
                "GEMINI_API_KEY no configurada. "
                "Copia .env.example → .env y añade tu clave."
            )
            return

        try:
            from google import genai
            from google.genai import types as gtypes

            self._client = genai.Client(api_key=api_key)
            self._types  = gtypes
            self.model   = model_name

            self.available       = True
            self.image_available = True   # se desactiva si falla la primera llamada
            self.error_msg       = None
            logger.info("Gemini configurado: modelo=%s", model_name)

        except ImportError:
            self.available       = False
            self.image_available = False
            self.error_msg       = (
                "Paquete google-genai no instalado. "
                "Ejecuta: pip install google-genai"
            )
        except Exception as exc:
            self.available       = False
            self.image_available = False
            self.error_msg       = f"Error inicializando Gemini: {exc}"

    # ── Texto libre ──────────────────────────────────────────
    def generate_text(self, prompt: str, temperature: float = 0.8) -> str:
        self._assert_available()
        try:
            response = self._client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=self._types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=8192,
                ),
            )
            return response.text.strip()
        except Exception as exc:
            logger.error("generate_text error: %s", exc)
            raise RuntimeError(f"Error generando texto: {exc}") from exc

    # ── JSON estructurado ─────────────────────────────────────
    def generate_json(self, prompt: str, temperature: float = 0.4) -> dict:
        """
        Usa response_mime_type='application/json' para que Gemini devuelva
        JSON válido directamente, evitando truncados y wrappers de markdown.
        """
        self._assert_available()
        try:
            response = self._client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=self._types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=8192,
                    response_mime_type="application/json",
                ),
            )
            return json.loads(response.text)

        except json.JSONDecodeError:
            # Fallback: extraer con regex por si el modelo ignoró el mime type
            logger.warning("JSON directo falló, intentando extracción regex")
            return self._extract_json(response.text)
        except Exception as exc:
            logger.error("generate_json error: %s", exc)
            raise RuntimeError(f"Error generando JSON: {exc}") from exc

    # ── Generación de imágenes ────────────────────────────────
    def generate_image(self, subject: str, topics: list) -> dict | None:
        """
        Genera una imagen educativa. Intenta Imagen 3 primero, luego
        gemini-2.0-flash-preview-image-generation como fallback.
        Retorna {'data': '<base64>', 'mime': 'image/jpeg'} o None si falla.
        """
        if not self.available:
            return None

        topics_str = ", ".join(topics[:4]) if topics else subject
        prompt = (
            f"Create a professional educational illustration about '{subject}'. "
            f"Key topics: {topics_str}. "
            "Style: modern flat design, dark background (#0a0118), "
            "vibrant purple (#8b5cf6) and cyan (#06b6d4) accents, "
            "minimalist, code-related metaphors, no text or labels. "
            "High quality, 16:9 aspect ratio."
        )

        # Intento 1: Imagen 3 (varios nombres de modelo según versión del API)
        for imagen_model in ["imagen-3.0-generate-002", "imagen-3.0-generate-001", "imagen-3.0-fast-generate-001"]:
            try:
                response = self._client.models.generate_images(
                    model=imagen_model,
                    prompt=prompt,
                    config=self._types.GenerateImagesConfig(
                        number_of_images=1,
                        output_mime_type="image/jpeg",
                        aspect_ratio="16:9",
                    ),
                )
                img_bytes = response.generated_images[0].image.image_bytes
                if img_bytes:
                    logger.info("Imagen generada con %s", imagen_model)
                    return {
                        "data": base64.b64encode(img_bytes).decode(),
                        "mime": "image/jpeg",
                    }
            except Exception as e1:
                logger.debug("Imagen model %s falló: %s", imagen_model, e1)
                continue

        # Intento 2: Gemini con modalidad IMAGE (gemini-2.0-flash-exp o gemini-2.0-flash)
        for flash_model in ["gemini-2.0-flash-exp", "gemini-2.0-flash", self.model]:
            try:
                response = self._client.models.generate_content(
                    model=flash_model,
                    contents=prompt,
                    config=self._types.GenerateContentConfig(
                        response_modalities=["IMAGE", "TEXT"],
                    ),
                )
                for part in response.candidates[0].content.parts:
                    if hasattr(part, "inline_data") and part.inline_data:
                        raw  = part.inline_data.data
                        mime = getattr(part.inline_data, "mime_type", "image/jpeg")
                        raw_bytes = raw if isinstance(raw, bytes) else (base64.b64decode(raw) if raw else None)
                        if raw_bytes:
                            logger.info("Imagen generada con %s", flash_model)
                            return {"data": base64.b64encode(raw_bytes).decode(), "mime": mime}
            except Exception as e2:
                logger.debug("Flash model %s imagen falló: %s", flash_model, e2)
                continue

        logger.warning("Todos los intentos de generación de imagen fallaron")
        self.image_available = False
        return None

    # ── Helpers ───────────────────────────────────────────────
    def _assert_available(self):
        if not self.available:
            raise RuntimeError(self.error_msg)

    @staticmethod
    def _extract_json(text: str) -> dict:
        for pat in [r"```json\s*([\s\S]+?)\s*```", r"```\s*([\s\S]+?)\s*```", r"(\{[\s\S]+\})"]:
            m = re.search(pat, text, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group(1).strip())
                except json.JSONDecodeError:
                    continue
        raise ValueError(f"No se pudo extraer JSON. Raw: {text[:300]}")

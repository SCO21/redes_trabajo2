"""
progress_tracker.py — Gestión del progreso del estudiante.

Persiste el estado de cada estudiante en un archivo JSON dentro de data/profiles/.
Maneja: unidades completadas, puntajes de quizzes, XP y badges.
"""

import os
import json
import uuid
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

PROFILES_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "profiles")

# Definición de badges y sus condiciones
BADGES = {
    "primer_paso":    {"icon": "🌱", "name": "Primer Paso",      "desc": "Completaste tu primera unidad"},
    "racha_3":        {"icon": "🔥", "name": "En Llamas",        "desc": "3 unidades completadas"},
    "racha_5":        {"icon": "⚡", "name": "Imparable",        "desc": "5 unidades completadas"},
    "racha_10":       {"icon": "🏆", "name": "Maestro",          "desc": "10 unidades completadas"},
    "perfecto":       {"icon": "💎", "name": "Perfección",       "desc": "Quiz con 5/5 respuestas"},
    "modulo_completo":{"icon": "🎯", "name": "Módulo Completo",  "desc": "Terminaste un módulo entero"},
    "quiz_maestro":   {"icon": "🧠", "name": "Quiz Maestro",     "desc": "Promedio de quizzes ≥ 80%"},
}


class ProgressTracker:
    """Lee y escribe el progreso del estudiante en disco."""

    def __init__(self, student_id: str):
        os.makedirs(PROFILES_DIR, exist_ok=True)
        self.student_id = student_id
        self.path = os.path.join(PROFILES_DIR, f"{student_id}.json")
        self.data = self._load()

    # ------------------------------------------------------------------
    # Carga / guardado
    # ------------------------------------------------------------------

    def _load(self) -> dict:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {
            "student_id": self.student_id,
            "name": "Estudiante",
            "level": "principiante",
            "goal": "other",
            "language": "Python",
            "current_course_id": None,
            "xp": 0,
            "badges": [],
            "completed_units": [],
            "quiz_scores": {},        # unit_id → {score, total, pct, date}
            "created_at": datetime.utcnow().isoformat(),
            "last_active": datetime.utcnow().isoformat(),
        }

    def save(self):
        self.data["last_active"] = datetime.utcnow().isoformat()
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except IOError as exc:
            logger.error("Error guardando perfil %s: %s", self.student_id, exc)

    # ------------------------------------------------------------------
    # Perfil
    # ------------------------------------------------------------------

    def update_profile(self, name: str, level: str, goal: str, language: str):
        self.data.update({"name": name, "level": level, "goal": goal, "language": language})
        self.save()

    def set_course(self, course_id: str):
        self.data["current_course_id"] = course_id
        self.save()

    # ------------------------------------------------------------------
    # Unidades y quizzes
    # ------------------------------------------------------------------

    def mark_unit_complete(self, unit_id: str, xp_gained: int = 100):
        if unit_id not in self.data["completed_units"]:
            self.data["completed_units"].append(unit_id)
            self.data["xp"] += xp_gained
            self._check_badges()
            self.save()

    def record_quiz(self, unit_id: str, score: int, total: int):
        pct = round((score / total) * 100) if total else 0
        self.data["quiz_scores"][unit_id] = {
            "score": score,
            "total": total,
            "pct": pct,
            "date": datetime.utcnow().isoformat(),
        }
        # XP por quiz: 50 base + bonus por puntaje
        xp = 50 + int(pct * 0.5)
        self.data["xp"] += xp
        self._check_badges()
        self.save()
        return pct

    def is_unit_complete(self, unit_id: str) -> bool:
        return unit_id in self.data["completed_units"]

    def get_quiz_score(self, unit_id: str) -> dict | None:
        return self.data["quiz_scores"].get(unit_id)

    # ------------------------------------------------------------------
    # Estadísticas
    # ------------------------------------------------------------------

    def get_stats(self) -> dict:
        scores = list(self.data["quiz_scores"].values())
        avg_pct = round(sum(s["pct"] for s in scores) / len(scores)) if scores else 0
        return {
            "xp": self.data["xp"],
            "completed_units": len(self.data["completed_units"]),
            "quizzes_taken": len(scores),
            "avg_quiz_pct": avg_pct,
            "badges": [BADGES[b] for b in self.data["badges"] if b in BADGES],
            "level": self.data["level"],
            "language": self.data["language"],
        }

    # ------------------------------------------------------------------
    # Badges (gamificación)
    # ------------------------------------------------------------------

    def _check_badges(self):
        earned = self.data["badges"]
        completed = len(self.data["completed_units"])
        scores = self.data["quiz_scores"].values()

        def grant(badge_id):
            if badge_id not in earned:
                earned.append(badge_id)
                logger.info("Badge desbloqueado: %s para %s", badge_id, self.student_id)

        if completed >= 1:  grant("primer_paso")
        if completed >= 3:  grant("racha_3")
        if completed >= 5:  grant("racha_5")
        if completed >= 10: grant("racha_10")
        if any(s["score"] == s["total"] and s["total"] > 0 for s in scores):
            grant("perfecto")
        if scores:
            avg = sum(s["pct"] for s in scores) / len(scores)
            if avg >= 80:
                grant("quiz_maestro")


# ------------------------------------------------------------------
# Helpers de sesión
# ------------------------------------------------------------------

def get_or_create_student_id(session: dict) -> str:
    """Obtiene el student_id de la sesión o genera uno nuevo."""
    if "student_id" not in session:
        session["student_id"] = str(uuid.uuid4())
    return session["student_id"]

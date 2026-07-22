"""
course_generator.py — Motor de generación de cursos mediante prompts al LLM.

Prompts diseñados para cursos ricos, personalizados y didácticamente sólidos.
"""

import uuid
import logging
from .llm_client import LLMClient

logger = logging.getLogger(__name__)


class CourseGenerator:
    """Genera cursos educativos personalizados usando Gemini."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    # ── 1. Evaluación del estudiante ─────────────────────────

    def assess_student(self, name: str, background: str, goal: str, lang_pref: str = "") -> dict:
        goal_labels = {
            "data_science": "Ciencia de Datos, Machine Learning e Inteligencia Artificial",
            "frontend":  "Desarrollo Frontend (interfaces web modernas con React/Vue)",
            "backend":   "Desarrollo Backend (APIs, servidores y bases de datos)",
            "fullstack": "Desarrollo Full Stack (aplicaciones web completas)",
            "mobile":    "Desarrollo de Aplicaciones Móviles (iOS y Android)",
            "automation":"Automatización, Scripting y DevOps",
            "other":     "Programación General y fundamentos",
        }
        goal_text = goal_labels.get(goal, goal)

        prompt = f"""Eres un tutor experto en programación con 15 años de experiencia enseñando a estudiantes latinoamericanos de todos los niveles. Tu rol es evaluar el perfil de un estudiante y diseñar la mejor ruta de aprendizaje posible.

ESTUDIANTE:
- Nombre: {name}
- Conocimientos previos: {background.strip() if background.strip() else "Sin experiencia previa en programación"}
- Objetivo de carrera: {goal_text}
- Lenguaje preferido: {lang_pref if lang_pref else "Sin preferencia (tú eliges el mejor)"}

Tu evaluación debe considerar:
1. El nivel real del estudiante basado en sus conocimientos previos
2. El lenguaje más adecuado para su objetivo específico
3. Las áreas que debe priorizar para alcanzar su objetivo rápidamente
4. Un mensaje de bienvenida cálido, personalizado y motivador que lo entusiasme

Retorna este JSON exacto:
{{
  "level": "principiante",
  "recommended_language": "Python",
  "focus_areas": ["Área prioritaria 1", "Área prioritaria 2", "Área prioritaria 3", "Área prioritaria 4"],
  "welcome_message": "Mensaje cálido y motivador de 3-4 oraciones, usando el nombre del estudiante y siendo específico sobre su objetivo",
  "estimated_weeks": 10,
  "reasoning": "Justificación breve del nivel y lenguaje elegido (1-2 oraciones)"
}}"""

        return self.llm.generate_json(prompt)

    # ── 2. Estructura del curso ──────────────────────────────

    def generate_course_structure(
        self, name: str, level: str, goal: str, language: str, focus_areas: list
    ) -> dict:
        focus_str = ", ".join(focus_areas) if focus_areas else "fundamentos generales"
        goal_labels = {
            "data_science": "Ciencia de Datos y Machine Learning",
            "frontend":  "Desarrollo Frontend",
            "backend":   "Desarrollo Backend",
            "fullstack": "Desarrollo Full Stack",
            "mobile":    "Aplicaciones Móviles",
            "automation":"Automatización y Scripting",
            "other":     "Programación General",
        }
        goal_text = goal_labels.get(goal, goal)

        prompt = f"""Eres un diseñador curricular experto en educación tecnológica con experiencia en Coursera, edX y Platzi. Tu trabajo es crear el curso de programación más personalizado, completo y efectivo posible.

PERFIL DEL ESTUDIANTE:
- Nombre: {name}
- Nivel actual: {level}
- Objetivo profesional: {goal_text}
- Lenguaje principal: {language}
- Áreas de enfoque: {focus_str}

REQUISITOS DEL CURSO:
- Exactamente 5 módulos temáticos con progresión didáctica clara
- Cada módulo debe tener entre 3 y 4 unidades
- El primer módulo debe consolidar bases, los últimos deben ser aplicados y prácticos
- Los nombres deben ser motivadores y claros (no genéricos como "Módulo 1")
- Cada unidad debe tener temas concretos (mínimo 4 topics por unidad)
- El tiempo estimado debe ser realista (20-60 min por unidad)

Retorna EXACTAMENTE este JSON (sin texto extra):
{{
  "title": "Título atractivo y específico del curso (ej: 'Python para Data Science: De Cero a Machine Learning')",
  "description": "Descripción motivadora de 2 oraciones sobre qué lograrán exactamente al terminar",
  "level": "{level}",
  "language": "{language}",
  "goal": "{goal}",
  "total_weeks": 10,
  "student_name": "{name}",
  "modules": [
    {{
      "id": "mod_1",
      "title": "Título específico del módulo",
      "description": "Descripción de lo que dominarán en este módulo",
      "icon": "🐍",
      "order": 1,
      "units": [
        {{
          "id": "mod_1_unit_1",
          "title": "Título concreto de la unidad",
          "description": "Una oración específica sobre lo que aprenderán y por qué importa en la práctica",
          "topics": ["Concepto 1", "Concepto 2", "Concepto 3", "Ejemplo práctico", "Aplicación real"],
          "estimated_minutes": 35,
          "difficulty": "básico",
          "content": null,
          "image": null,
          "quiz": null,
          "completed": false,
          "score": null
        }}
      ]
    }}
  ]
}}"""

        data = self.llm.generate_json(prompt)
        course_id = str(uuid.uuid4())
        data["id"] = course_id

        # Asegurar que los IDs de las unidades sean únicos e incluyan el ID del curso
        for mod in data.get("modules", []):
            for unit in mod.get("units", []):
                raw_id = unit.get("id", "unit")
                unit["id"] = f"{course_id}_{raw_id}"

        return data

    # ── 3. Contenido de unidad ───────────────────────────────

    def generate_unit_content(
        self,
        course_title: str,
        module_title: str,
        unit_title: str,
        topics: list,
        level: str,
        language: str,
        student_name: str = "estudiante",
    ) -> str:
        topics_str = ", ".join(topics) if topics else unit_title

        prompt = f"""Eres el mejor profesor de {language} del mundo. Estás creando contenido para {student_name}, que está aprendiendo {language} con el objetivo de dominar {course_title}.

CONTEXTO:
- Módulo: {module_title}
- Unidad: {unit_title}
- Temas a cubrir: {topics_str}
- Nivel: {level}

ESTRUCTURA OBLIGATORIA DEL CONTENIDO (en Markdown):

## 🎯 ¿Por qué importa esto?
(2-3 oraciones motivadoras con una aplicación real concreta. Ej: "Netflix usa X para..." o "Esta técnica te permitirá...")

## 🔑 Conceptos Fundamentales
(Explica cada tema con claridad progresiva. Usa analogías cuando sea útil. Mínimo 3 conceptos bien desarrollados.)

## 💻 En la Práctica — Código
(2-3 bloques de código en {language.lower()}, bien comentados en español, con output esperado. Progresivos: simple → más complejo.)

## 🧩 Caso de Uso Real
(Un ejemplo completo y realista que integre todos los conceptos. Como si fuera un mini-proyecto.)

## 💡 Puntos Clave
(Lista de 5-6 bullets con los conceptos más importantes a recordar)

## 🎯 Reto Personal
(1-2 ejercicios prácticos que el estudiante pueda hacer ahora mismo, con pistas claras)

---
(Cierre de 1-2 oraciones muy motivadoras, usando el nombre {student_name})

REGLAS:
- Código siempre en bloques ``` {language.lower()}
- Tono: mentor personal, cálido pero profesional
- Emojis solo en encabezados
- Extensión: 30-40 minutos de lectura/práctica
- Incluir errores comunes a evitar cuando sea relevante"""

        return self.llm.generate_text(prompt, temperature=0.75)

    # ── 4. Quiz ──────────────────────────────────────────────

    def generate_quiz(
        self,
        unit_title: str,
        topics: list,
        level: str,
        language: str,
    ) -> dict:
        topics_str = ", ".join(topics) if topics else unit_title

        prompt = f"""Crea un quiz educativo de EXACTAMENTE 5 preguntas sobre "{unit_title}".
Temas: {topics_str} | Nivel: {level} | Lenguaje: {language}

DISTRIBUCIÓN:
- Preguntas 1-2: Comprensión conceptual (selección múltiple, 4 opciones)
- Pregunta 3: Análisis de código en {language} (selección múltiple, 4 opciones)
- Pregunta 4: Verdadero o Falso sobre un concepto importante
- Pregunta 5: Aplicación práctica (selección múltiple, 4 opciones)

REGLAS:
- Preguntas progresivas: fácil → difícil
- Sin ambigüedad: una sola respuesta claramente correcta
- Explicaciones educativas que enseñen, no solo confirmen
- En español, código en {language}

Retorna EXACTAMENTE este JSON:
{{
  "questions": [
    {{
      "id": 1,
      "type": "multiple_choice",
      "question": "Pregunta clara aquí",
      "options": ["Opción A", "Opción B", "Opción C", "Opción D"],
      "correct": 0,
      "explanation": "Explicación que enseña por qué esta es la correcta y qué está mal en las otras"
    }},
    {{
      "id": 4,
      "type": "true_false",
      "question": "Afirmación sobre {unit_title}",
      "options": ["Verdadero", "Falso"],
      "correct": 0,
      "explanation": "Explicación detallada"
    }}
  ]
}}"""

        return self.llm.generate_json(prompt)

    # ── 5. Feedback personalizado ────────────────────────────

    def generate_quiz_feedback(
        self,
        unit_title: str,
        score: int,
        total: int,
        correct_topics: list,
        wrong_topics: list,
        student_name: str = "estudiante",
    ) -> str:
        pct = round((score / total) * 100) if total > 0 else 0
        correct_str = ", ".join(correct_topics[:3]) if correct_topics else "varios temas"
        wrong_str   = ", ".join(wrong_topics[:3])   if wrong_topics   else "algunos conceptos"

        prompt = f"""Eres un tutor empático y motivador. {student_name} acaba de completar el quiz de "{unit_title}".

RESULTADO: {score}/{total} ({pct}%)
✅ Respondió bien: {correct_str}
❌ Tuvo dificultad con: {wrong_str if wrong_topics else "nada, ¡todo correcto!"}

Escribe un feedback de EXACTAMENTE 3-4 oraciones siguiendo estas pautas:
- Si puntaje ≥ 80%: Celebración efusiva y específica + anécdota motivadora sobre el concepto
- Si 60-79%: Reconocimiento genuino del progreso + qué repasar específicamente + motivación
- Si < 60%: Empatía real (es normal equivocarse) + explicación simple de los conceptos fallidos + animarlo con fuerza

Tono: como un amigo experto que genuinamente quiere que el estudiante tenga éxito.
Solo el texto del feedback. Sin markdown. 1-2 emojis máximo."""

        return self.llm.generate_text(prompt, temperature=0.85)

    # ── 6. Imagen educativa ──────────────────────────────────

    def generate_unit_image(
        self, unit_title: str, topics: list
    ) -> dict | None:
        """Genera una imagen ilustrativa para la unidad. Retorna dict o None."""
        return self.llm.generate_image(unit_title, topics)

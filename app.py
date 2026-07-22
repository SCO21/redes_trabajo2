"""
app.py — Servidor Flask del Agente Educativo de Programación.

Rutas principales:
  /                          → Onboarding del estudiante
  /course/<id>               → Vista general del curso
  /course/<id>/unit/<uid>    → Contenido de unidad + quiz
  /progress                  → Dashboard de progreso del estudiante
  /samples                   → Cursos de muestra pregenerados

API endpoints:
  POST /api/assess            → Evalúa el perfil del estudiante
  POST /api/generate_course   → Genera la estructura del curso
  POST /api/generate_content  → Genera contenido de una unidad
  POST /api/generate_quiz     → Genera quiz de una unidad
  POST /api/submit_quiz       → Evalúa respuestas del quiz
  POST /api/mark_complete     → Marca una unidad como completada
  GET  /api/status            → Estado del agente (API key, modelo)
"""

import os
import json
import uuid
import logging
from pathlib import Path

import markdown
from flask import (
    Flask, render_template, request, session,
    redirect, url_for, jsonify, abort
)
from dotenv import load_dotenv

from markupsafe import Markup
from agent.llm_client import LLMClient
from agent.course_generator import CourseGenerator
from agent.progress_tracker import ProgressTracker, get_or_create_student_id

# ------------------------------------------------------------------
# Configuración
# ------------------------------------------------------------------
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-irna-2026")

BASE_DIR    = Path(__file__).parent
COURSES_DIR = BASE_DIR / "data" / "courses"
SAMPLES_DIR = BASE_DIR / "data" / "samples"
COURSES_DIR.mkdir(parents=True, exist_ok=True)

# Inicializar LLM y generador (singleton de la app)
llm       = LLMClient()
generator = CourseGenerator(llm)

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def load_course(course_id: str) -> dict | None:
    path = COURSES_DIR / f"{course_id}.json"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


def save_course(course: dict):
    path = COURSES_DIR / f"{course['id']}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(course, f, ensure_ascii=False, indent=2)


def find_unit(course: dict, unit_id: str) -> tuple[dict | None, dict | None]:
    """Retorna (module, unit) dado un unit_id, o (None, None) si no existe."""
    for mod in course.get("modules", []):
        for unit in mod.get("units", []):
            if unit["id"] == unit_id:
                return mod, unit
    return None, None


def get_next_unit(course: dict, unit_id: str) -> dict | None:
    """Retorna la unidad siguiente en el curso, o None si es la última."""
    all_units = [u for mod in course["modules"] for u in mod["units"]]
    for i, u in enumerate(all_units):
        if u["id"] == unit_id and i + 1 < len(all_units):
            return all_units[i + 1]
    return None


def render_md(text: str) -> str:
    """Convierte Markdown a HTML. El contenido proviene del LLM propio, no de input del usuario."""
    html = markdown.markdown(
        text,
        extensions=["fenced_code", "tables", "nl2br"],
    )
    return html


def course_stats(course: dict, tracker: ProgressTracker) -> dict:
    """Calcula estadísticas de progreso del curso."""
    total = sum(len(m["units"]) for m in course["modules"])
    done  = sum(1 for m in course["modules"] for u in m["units"]
                if tracker.is_unit_complete(u["id"]))
    return {
        "total_units": total,
        "completed":   done,
        "pct": round((done / total) * 100) if total else 0,
    }


# ------------------------------------------------------------------
# Rutas HTML
# ------------------------------------------------------------------

@app.route("/")
def index():
    student_id = get_or_create_student_id(session)
    tracker    = ProgressTracker(student_id)
    current    = tracker.data.get("current_course_id")
    course     = load_course(current) if current else None
    return render_template(
        "index.html",
        llm_available=llm.available,
        llm_error=llm.error_msg,
        current_course=course,
        student=tracker.data,
    )


@app.route("/course/<course_id>")
def course_view(course_id):
    course = load_course(course_id)
    if not course:
        abort(404)
    student_id = get_or_create_student_id(session)
    tracker    = ProgressTracker(student_id)
    stats      = course_stats(course, tracker)

    # Anotar estado de cada unidad en el objeto curso (para el template)
    for mod in course["modules"]:
        for unit in mod["units"]:
            uid = unit["id"]
            unit["_completed"] = tracker.is_unit_complete(uid)
            unit["_score"]     = tracker.get_quiz_score(uid)
            unit["_has_content"] = bool(unit.get("content"))

    return render_template(
        "course.html",
        course=course,
        stats=stats,
        student=tracker.data,
    )


@app.route("/course/<course_id>/unit/<unit_id>")
def unit_view(course_id, unit_id):
    course = load_course(course_id)
    if not course:
        abort(404)
    mod, unit = find_unit(course, unit_id)
    if not unit:
        abort(404)

    student_id = get_or_create_student_id(session)
    tracker    = ProgressTracker(student_id)
    next_unit  = get_next_unit(course, unit_id)

    # Renderizar markdown si ya hay contenido
    content_html = None
    if unit.get("content"):
        content_html = render_md(unit["content"])

    return render_template(
        "unit.html",
        course=course,
        module=mod,
        unit=unit,
        content_html=content_html,
        next_unit=next_unit,
        completed=tracker.is_unit_complete(unit_id),
        quiz_score=tracker.get_quiz_score(unit_id),
        llm_available=llm.available,
        llm_error=llm.error_msg,
    )


@app.route("/progress")
def progress_view():
    student_id = get_or_create_student_id(session)
    tracker    = ProgressTracker(student_id)
    stats      = tracker.get_stats()
    course     = None
    c_stats    = {}

    cid = tracker.data.get("current_course_id")
    if cid:
        course = load_course(cid)
        if course:
            c_stats = course_stats(course, tracker)
            # Anotar estado unidades
            for mod in course["modules"]:
                for unit in mod["units"]:
                    uid = unit["id"]
                    unit["_completed"] = tracker.is_unit_complete(uid)
                    unit["_score"]     = tracker.get_quiz_score(uid)

    return render_template(
        "progress.html",
        student=tracker.data,
        stats=stats,
        course=course,
        c_stats=c_stats,
    )


@app.route("/samples")
def samples_view():
    samples = []
    for p in sorted(SAMPLES_DIR.glob("*.json")):
        try:
            with open(p, encoding="utf-8") as f:
                s = json.load(f)
            total = sum(len(m["units"]) for m in s.get("modules", []))
            samples.append({
                "file": p.stem,
                "title": s.get("title", p.stem),
                "description": s.get("description", ""),
                "level": s.get("level", ""),
                "language": s.get("language", ""),
                "total_units": total,
            })
        except Exception:
            pass
    return render_template("samples.html", samples=samples)


@app.route("/load_sample/<sample_name>")
def load_sample(sample_name):
    path = SAMPLES_DIR / f"{sample_name}.json"
    if not path.exists():
        abort(404)
    with open(path, encoding="utf-8") as f:
        course = json.load(f)

    # Obtener el student_id y generar un ID de curso determinista para este estudiante y demo
    student_id = get_or_create_student_id(session)
    course_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{student_id}_{sample_name}"))
    course["id"] = course_id

    # Asegurar que los IDs de las unidades sean únicos en esta carga del curso
    for mod in course.get("modules", []):
        for unit in mod.get("units", []):
            raw_id = unit.get("id", "unit")
            unit["id"] = f"{course_id}_{raw_id}"

    save_course(course)

    tracker = ProgressTracker(student_id)
    tracker.update_profile(
        name=tracker.data.get("name", "Estudiante"),
        level=course.get("level", "principiante"),
        goal=course.get("goal", "other"),
        language=course.get("language", "Python"),
    )
    tracker.set_course(course["id"])

    return redirect(url_for("course_view", course_id=course["id"]))


# ------------------------------------------------------------------
# API — Evaluación y generación
# ------------------------------------------------------------------

@app.route("/api/assess", methods=["POST"])
def api_assess():
    """Evalúa el perfil del estudiante con el LLM."""
    if not llm.available:
        return jsonify({"error": llm.error_msg}), 503

    body = request.get_json(silent=True) or {}
    name    = body.get("name", "").strip() or "Estudiante"
    background = body.get("background", "").strip()
    goal    = body.get("goal", "other")
    lang    = body.get("language_preference", "")

    try:
        result = generator.assess_student(name, background, goal, lang)
        return jsonify(result)
    except Exception as exc:
        logger.exception("Error en assess_student")
        return jsonify({"error": str(exc)}), 500


@app.route("/api/generate_course", methods=["POST"])
def api_generate_course():
    """Genera la estructura del curso y la persiste en disco."""
    if not llm.available:
        return jsonify({"error": llm.error_msg}), 503

    body = request.get_json(silent=True) or {}
    name     = body.get("name", "Estudiante")
    level    = body.get("level", "principiante")
    goal     = body.get("goal", "other")
    language = body.get("language", "Python")
    focus    = body.get("focus_areas", [])

    try:
        course = generator.generate_course_structure(name, level, goal, language, focus)
        save_course(course)

        student_id = get_or_create_student_id(session)
        tracker    = ProgressTracker(student_id)
        tracker.update_profile(name, level, goal, language)
        tracker.set_course(course["id"])

        return jsonify({"course_id": course["id"], "title": course["title"]})
    except Exception as exc:
        logger.exception("Error en generate_course")
        return jsonify({"error": str(exc)}), 500


@app.route("/api/generate_content", methods=["POST"])
def api_generate_content():
    """Genera el contenido Markdown de una unidad y lo guarda en el curso."""
    if not llm.available:
        return jsonify({"error": llm.error_msg}), 503

    body    = request.get_json(silent=True) or {}
    cid     = body.get("course_id")
    uid     = body.get("unit_id")
    course  = load_course(cid) if cid else None

    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404

    mod, unit = find_unit(course, uid)
    if not unit:
        return jsonify({"error": "Unidad no encontrada"}), 404

    try:
        content = generator.generate_unit_content(
            course_title=course["title"],
            module_title=mod["title"],
            unit_title=unit["title"],
            topics=unit.get("topics", []),
            level=course.get("level", "principiante"),
            language=course.get("language", "Python"),
            student_name=course.get("student_name", "estudiante"),
        )
        unit["content"] = content
        save_course(course)
        return jsonify({"content_html": render_md(content)})
    except Exception as exc:
        logger.exception("Error generando contenido")
        return jsonify({"error": str(exc)}), 500


@app.route("/api/generate_image", methods=["POST"])
def api_generate_image():
    """Genera imagen educativa IA (Imagen 3 / Gemini Flash) para una unidad."""
    if not llm.available:
        return jsonify({"error": llm.error_msg}), 503
    if not llm.image_available:
        return jsonify({"error": "Generación de imágenes no disponible para este modelo"}), 503

    body   = request.get_json(silent=True) or {}
    cid    = body.get("course_id")
    uid    = body.get("unit_id")
    course = load_course(cid) if cid else None

    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404

    mod, unit = find_unit(course, uid)
    if not unit:
        return jsonify({"error": "Unidad no encontrada"}), 404

    try:
        result = generator.generate_unit_image(unit["title"], unit.get("topics", []))
        if not result:
            return jsonify({"error": "No se pudo generar la imagen. Verifica que tu plan de Gemini soporta generación de imágenes."}), 503
        unit["image"] = result
        save_course(course)
        return jsonify(result)
    except Exception as exc:
        logger.exception("Error generando imagen")
        return jsonify({"error": str(exc)}), 500


@app.route("/api/generate_quiz", methods=["POST"])
def api_generate_quiz():
    """Genera el quiz de una unidad y lo guarda en el curso."""
    if not llm.available:
        return jsonify({"error": llm.error_msg}), 503

    body   = request.get_json(silent=True) or {}
    cid    = body.get("course_id")
    uid    = body.get("unit_id")
    course = load_course(cid) if cid else None

    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404

    mod, unit = find_unit(course, uid)
    if not unit:
        return jsonify({"error": "Unidad no encontrada"}), 404

    try:
        quiz = generator.generate_quiz(
            unit_title=unit["title"],
            topics=unit.get("topics", []),
            level=course.get("level", "principiante"),
            language=course.get("language", "Python"),
        )
        unit["quiz"] = quiz
        save_course(course)
        return jsonify(quiz)
    except Exception as exc:
        logger.exception("Error generando quiz")
        return jsonify({"error": str(exc)}), 500


@app.route("/api/submit_quiz", methods=["POST"])
def api_submit_quiz():
    """Evalúa las respuestas del quiz y retorna score + feedback."""
    body     = request.get_json(silent=True) or {}
    cid      = body.get("course_id")
    uid      = body.get("unit_id")
    answers  = body.get("answers", {})   # {question_id: selected_index}
    course   = load_course(cid) if cid else None

    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404

    mod, unit = find_unit(course, uid)
    if not unit or not unit.get("quiz"):
        return jsonify({"error": "Quiz no disponible"}), 404

    questions = unit["quiz"].get("questions", [])
    if not questions:
        return jsonify({"error": "Quiz vacío"}), 400

    # Evaluar respuestas
    results = []
    correct = 0
    correct_topics, wrong_topics = [], []

    for q in questions:
        qid        = str(q["id"])
        selected   = answers.get(qid)
        is_correct = selected is not None and int(selected) == int(q["correct"])
        if is_correct:
            correct += 1
            correct_topics.append(q["question"][:40])
        else:
            wrong_topics.append(q["question"][:40])
        results.append({
            "id":          qid,
            "correct":     is_correct,
            "selected":    selected,
            "right_index": q["correct"],
            "explanation": q.get("explanation", ""),
        })

    total = len(questions)
    pct   = round((correct / total) * 100) if total else 0

    # Registrar en el tracker
    student_id = get_or_create_student_id(session)
    tracker    = ProgressTracker(student_id)
    tracker.record_quiz(uid, correct, total)

    # Guardar score en el curso
    unit["score"] = pct
    save_course(course)

    # Feedback con LLM (opcional: si no disponible, usa texto estático)
    feedback = _static_feedback(pct)
    if llm.available:
        try:
            feedback = generator.generate_quiz_feedback(
                unit["title"], correct, total, correct_topics, wrong_topics
            )
        except Exception:
            pass   # usar feedback estático como fallback

    return jsonify({
        "score":    correct,
        "total":    total,
        "pct":      pct,
        "results":  results,
        "feedback": feedback,
        "xp_gained": 50 + int(pct * 0.5),
    })


@app.route("/api/mark_complete", methods=["POST"])
def api_mark_complete():
    """Marca una unidad como completada y actualiza el tracker."""
    body = request.get_json(silent=True) or {}
    uid  = body.get("unit_id")
    if not uid:
        return jsonify({"error": "unit_id requerido"}), 400

    student_id = get_or_create_student_id(session)
    tracker    = ProgressTracker(student_id)
    tracker.mark_unit_complete(uid)
    stats = tracker.get_stats()
    return jsonify({"ok": True, "xp": stats["xp"], "badges": stats["badges"]})


@app.route("/api/status")
def api_status():
    """Retorna el estado del agente."""
    return jsonify({
        "llm_available": llm.available,
        "llm_error":     llm.error_msg,
        "model":         os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
    })


# ------------------------------------------------------------------
# Helpers internos
# ------------------------------------------------------------------

def _static_feedback(pct: int) -> str:
    if pct >= 80:
        return (
            f"¡Excelente trabajo! Obtuviste {pct}% — dominas el tema a la perfección. 🎉 "
            "Sigue así, estás construyendo bases sólidas de programación. ¡A por el siguiente reto!"
        )
    elif pct >= 60:
        return (
            f"¡Buen esfuerzo! Lograste {pct}%. Estás en el camino correcto. 💪 "
            "Te recomiendo revisar las preguntas incorrectas antes de continuar. ¡Tú puedes!"
        )
    else:
        return (
            f"Obtuviste {pct}% — no te desanimes, aprender cuesta trabajo y eso es completamente normal. 🌱 "
            "Vuelve a leer el contenido de la unidad, especialmente los ejemplos de código, y vuelve a intentarlo. "
            "¡Cada intento te hace más fuerte!"
        )


# ------------------------------------------------------------------
# Error handlers
# ------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, msg="Página no encontrada"), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, msg="Error interno del servidor"), 500


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)

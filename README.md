# 🤖 CodeMentor AI — Agente Educativo de Programación con LLMs

**Trabajo 2 · IRNA 2026 · Universidad Nacional de Colombia**

Agente educativo interactivo que genera cursos de programación personalizados, evaluaciones y retroalimentación usando Google Gemini AI.

## 📋 Requisitos

- Python 3.10+
- Cuenta en Google AI Studio (para la API key de Gemini)

## 🚀 Instalación y Ejecución

```bash
# 1. Entrar a la carpeta
cd trabajo2

# 2. (Recomendado) Crear entorno virtual
python -m venv venv
source venv/bin/activate   # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar API key
cp .env.example .env
# Editar .env y añadir tu GEMINI_API_KEY

# 5. Ejecutar
python app.py
# Abrir http://localhost:5000
```

## 🎮 Modo Demo (sin API key)

Si no tienes API key, puedes explorar los cursos pregenerados:
1. Ejecuta `python app.py` sin configurar `.env`
2. Ve a http://localhost:5000/samples
3. Carga cualquiera de los cursos de muestra

## 📁 Estructura del Proyecto

```
trabajo2/
├── app.py                        # Servidor Flask (rutas y API)
├── .env.example                  # Plantilla de configuración
├── requirements.txt              # Dependencias Python
├── agent/
│   ├── llm_client.py             # Cliente Gemini
│   ├── course_generator.py       # Motor de generación (prompts)
│   └── progress_tracker.py       # Seguimiento de progreso + gamificación
├── data/
│   └── samples/                  # Cursos de muestra pregenerados
│       ├── sample_python_datascience.json
│       └── sample_javascript_frontend.json
├── templates/                    # Plantillas HTML (Jinja2)
│   ├── base.html, index.html, course.html, unit.html, progress.html
│   └── samples.html, error.html
├── static/
│   ├── css/style.css             # Estilos dark-mode
│   └── js/main.js                # Utilidades JavaScript
└── reporte_tecnico_trabajo2.docx # Reporte técnico del proyecto
```

## 🔑 Variables de Entorno

| Variable | Descripción | Por defecto |
|----------|-------------|-------------|
| `GEMINI_API_KEY` | **Requerida** · API key de Google AI Studio | — |
| `GEMINI_MODEL` | Modelo a usar | `gemini-1.5-flash` |
| `FLASK_SECRET_KEY` | Clave secreta de sesiones | valor dev |
| `PORT` | Puerto del servidor | `5000` |
| `DEBUG` | Modo debug | `True` |

## 🎯 Funcionalidades

- **Evaluación de perfil**: El agente evalúa conocimientos previos y clasifica al estudiante
- **Generación de curso**: 4-5 módulos con 3-4 unidades cada uno, adaptados al perfil
- **Contenido bajo demanda**: Cada unidad se genera al hacer clic (lazy loading)
- **Quizzes adaptativos**: 5 preguntas por unidad con retroalimentación personalizada
- **Sistema de XP y badges**: Gamificación para mantener la motivación
- **Navegación completa**: Puedes ver toda la estructura del curso antes de generar contenido

## 👥 Integrantes

- Simón Cardona Yepes
- Santiago José Castilla  
- Juan Miguel Marquez Barón

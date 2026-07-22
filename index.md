# 🌐 CodeMentor AI — Agente Educativo de Programación con LLMs
## **Reporte Técnico de Desarrollo e Implementación**

**Trabajo 2 · Introducción a las Redes Neuronales y Algoritmos Bioinspirados (IRNA 2026)**  
**Universidad Nacional de Colombia — Departamento de Ingeniería de Sistemas y Computación · Sede Medellín**

**Integrantes:**
- **Simón Cardona Yepes**
- **Santiago José Castilla**
- **Juan Miguel Márquez Barón**

*Fecha de Entrega: 21 de Julio de 2026*

---

## 📝 Resumen Ejecutivo

El presente reporte técnico detalla el desarrollo integral de **CodeMentor AI**, un agente educativo interactivo diseñado para transformar la enseñanza de la programación mediante la personalización masiva facilitada por Modelos de Lenguaje de Gran Escala (LLMs). El sistema utiliza una arquitectura cliente-servidor robusta desarrollada en **Python 3.13** y **Flask 3.0** que integra el SDK oficial `google-genai` (v1.0+) para la generación dinámica de currículos, lecciones bajo demanda (*lazy loading*), evaluaciones adaptativas e ilustraciones multimodales.

La implementación destaca por el uso de salidas estructuradas en JSON nativo (`response_mime_type="application/json"`), garantizando una interoperabilidad precisa entre la inteligencia artificial y la lógica de negocio. El documento expone la metodología de ingeniería de prompts aplicada, la gestión de cuotas mediante una cadena de *fallbacks* multimodelo (`gemini-2.0-flash`, `gemma-4-26b-a4b-it`, `gemini-2.0-flash-lite`) y un sistema de gamificación basado en Puntos de Experiencia (XP) e insignias (*badges*) que combate la deserción escolar.

Los hallazgos confirman que la calibración de temperatura diferenciada equilibra el rigor técnico con la naturalidad pedagógica, validado mediante dos cursos de muestra de alta calidad explorables sin necesidad de API key: *Python para Ciencia de Datos* (principiante) y *JavaScript Moderno y React* (intermedio).

---

## 1. Introducción y Justificación

### 1.1 Contexto y Justificación del Problema
La enseñanza de la programación a nivel global enfrenta una crisis de personalización. Los modelos tradicionales de enseñanza masiva, representados por los MOOCs convencionales, sufren de una "estandarización forzada" que ignora las trayectorias cognitivas individuales. En el contexto latinoamericano, esta brecha se acentúa por la disparidad en el acceso a tutorías personalizadas. Un estudiante con inclinaciones hacia el desarrollo móvil posee estructuras mentales y necesidades de sintaxis radicalmente distintas a uno enfocado en la computación científica.

La justificación de este proyecto radica en la capacidad actual de los LLMs para actuar como mediadores pedagógicos escalables. A diferencia de los sistemas expertos tradicionales, los modelos generativos actuales poseen una comprensión profunda del contexto lingüístico y técnico, permitiendo que la inteligencia artificial no solo responda dudas, sino que estructure secuencias didácticas completas. CodeMentor AI surge como una respuesta técnica a esta necesidad, utilizando el estado del arte en procesamiento de lenguaje natural para cerrar la brecha entre la ambición del estudiante y la complejidad del código.

![FIGURA 1: Mapa de disparidad en el aprendizaje de programación](data/figures/figura1_mapa_disparidad.png)

```mermaid
graph TD
    subgraph Plataformas_Tradicionales["Plataformas Tradicionales (Estáticas)"]
        A1["Estudiante A (Biología)"] --> B1["Ruta Estándar e Idéntica"]
        A2["Estudiante B (Backend Dev)"] --> B1
        B1 --> C1["Contenido Desalineado y Genérico"]
        C1 --> D1["Alta Frustración y Deserción > 85%"]
    end

    subgraph CodeMentor_AI["CodeMentor AI (Adaptativo con LLM)"]
        E1["Perfilamiento Adaptativo (Gemini AI)"] --> F1["Ruta A: Python para Data Science"]
        E1 --> F2["Ruta B: JavaScript & React Frontend"]
        F1 --> G1["Ejemplos contextualizados & Lazy Loading"]
        F2 --> G2["Conceptos avanzados & Quizzes a medida"]
        G1 --> H1["Aprendizaje Efectivo & Gamificación (XP/Badges)"]
        G2 --> H1
    end

    style Plataformas_Tradicionales fill:#331111,stroke:#ff4444,stroke-width:2px;
    style CodeMentor_AI fill:#113311,stroke:#44ff44,stroke-width:2px;
```
> **[FIGURA 1] Mapa de disparidad en el aprendizaje de programación**: Comparativa del flujo rígido en plataformas tradicionales frente a la personalización dinámica por perfilamiento en CodeMentor AI.

### 1.2 Objetivos del Proyecto
* **Objetivo General**:  
  Diseñar e implementar un agente educativo interactivo basado en LLMs que genere cursos de programación personalizados, evaluaciones adaptativas y retroalimentación motivadora para perfiles de estudiantes heterogéneos, con una interfaz web completa y un sistema de seguimiento de progreso gamificado.
* **Objetivos Específicos**:
  1. Implementar un módulo de evaluación de conocimientos previos que clasifique al estudiante en nivel principiante, intermedio o avanzado mediante interacción estructurada con Gemini.
  2. Diseñar prompts de ingeniería avanzada con esquemas JSON explícitos para la generación coherente de mallas curriculares, unidades de contenido, quizzes y retroalimentación adaptativa.
  3. Desarrollar una interfaz web responsiva que permita navegar por la estructura completa del curso y generar contenido bajo demanda (*lazy loading*) sin recargar la página.
  4. Implementar un sistema de gamificación con XP, badges e indicadores de avance para incrementar el enganche y la persistencia del estudiante.
  5. Validar el sistema mediante dos cursos de muestra con perfiles contrastantes y publicarlos para su exploración en "Modo Demo" sin requerir API key.

### 1.3 Alcances y Limitaciones
El sistema constituye un prototipo funcional de alta fidelidad. La generación de contenido depende de la disponibilidad y cuotas de la API de Gemini. La persistencia se gestiona de forma local mediante archivos JSON por sesión del estudiante. Por razones de seguridad en el navegador, el sistema no ejecuta código de forma remota, enfocándose en la comprensión teórica, el análisis sintáctico y la evaluación conceptual.

---

## 2. Metodología y Arquitectura General

### 2.1 Arquitectura del Sistema
La infraestructura tecnológica de CodeMentor AI se fundamenta en un ecosistema de alta eficiencia basado en **Python 3.13**. El servidor web se despliega sobre **Flask 3.0**, estructurando una API RESTful que conecta la interfaz de usuario con los módulos de inteligencia artificial.

```mermaid
flowchart TB
    subgraph CAPA_PRESENTACION["Capa de Presentación (Frontend)"]
        UI["Interfaz Web HTML5 / Vanilla CSS (Dark Mode)"]
        JS["JavaScript ES6 (Peticiones Fetch / AJAX)"]
    end

    subgraph CAPA_APLICACION["Capa de Aplicación (Backend Flask - Python 3.13)"]
        APP["app.py (Rutas y Controlador REST)"]
        GEN["CourseGenerator (Motor de Prompts)"]
        LLM["LLMClient (Cliente google-genai)"]
        TRACK["ProgressTracker (Gamificación XP / Badges)"]
    end

    subgraph CAPA_PERSISTENCIA["Capa de Servicios e Integración"]
        GEMINI["API Google Gemini / Imagen 3"]
        DATA["Persistencia Cursos y Usuarios (JSON)"]
    end

    UI <-->|Acción Usuario| JS
    JS <-->|JSON / REST| APP
    APP <--> GEN
    APP <--> TRACK
    GEN <--> LLM
    LLM <-->|HTTPS API / Structured JSON| GEMINI
    TRACK <-->|Lectura/Escritura| DATA

    style CAPA_PRESENTACION fill:#1f2937,stroke:#3b82f6,color:#fff
    style CAPA_APLICACION fill:#111827,stroke:#8b5cf6,color:#fff
    style CAPA_PERSISTENCIA fill:#064e3b,stroke:#10b981,color:#fff
```
> **[FIGURA 2] Diagrama de flujo de datos y arquitectura de capas**: Estructura de tres capas mostrando la separación limpia entre interfaz, controlador Flask y llamadas al SDK `google-genai`.

![FIGURA 2: Diagrama de arquitectura de capas](data/figures/figura2_arquitectura_capas.png)

---

## 3. Implementación Técnica e Ingeniería de Prompts

### 3.1 Integración con el SDK `google-genai` y Salidas Estructuradas
El componente central es la integración con el SDK oficial `google-genai` (v1.0+). Para evitar errores de parsing y garantizar la interoperabilidad con el backend en Flask, se utiliza el parámetro `response_mime_type="application/json"`, obligando al LLM a responder exclusivamente en JSON estricto:

```python
# Configuración de generación estructurada y Fallback Multimodelo (agent/llm_client.py)
import os, json, logging
from google import genai
from google.genai import types as gtypes

class LLMClient:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        self._client = genai.Client(api_key=api_key)
        self._types = gtypes

    def generate_json(self, prompt: str, temperature: float = 0.4) -> dict:
        # Cadena de resiliencia ante errores 429 (cuota) o 404 (deprecación)
        models_to_try = [self.model] + [
            m for m in ["gemini-2.0-flash", "gemma-4-26b-a4b-it", "gemini-2.0-flash-lite"]
            if m != self.model
        ]
        last_exc = None
        for target_model in models_to_try:
            try:
                config_args = {"temperature": temperature, "max_output_tokens": 8192}
                if "gemma" not in target_model:
                    config_args["response_mime_type"] = "application/json"

                response = self._client.models.generate_content(
                    model=target_model,
                    contents=prompt if "gemma" not in target_model else prompt + "\nResponde ÚNICAMENTE en JSON.",
                    config=self._types.GenerateContentConfig(**config_args)
                )
                return json.loads(response.text)
            except Exception as exc:
                last_exc = exc
        raise RuntimeError(f"Error generando JSON: {last_exc}")
```
> **[CÓDIGO 1] Configuración de generación estructurada y resiliencia en Python**: Método `generate_json()` que implementa la inyección de esquema MIME y la cadena de fallback transparente ante cuotas agotadas.

### 3.2 Familias de Prompts Diseñadas
El módulo `agent/course_generator.py` implementa cinco tipos de prompts especializados:
1. **Prompt de Perfilamiento**: Clasifica al estudiante y genera el mensaje de bienvenida motivador.
2. **Prompt de Estructura**: Construye la malla del curso en 4-5 módulos con 3-4 unidades cada uno.
3. **Prompt de Contenido de Unidad (Lazy Loading)**: Genera lecciones de 800-1200 palabras en Markdown con analogías y código comentado.
4. **Prompt de Quiz**: Genera 5 preguntas (opción múltiple, verdadero/falso, análisis de sintaxis) con explicaciones pedagógicas.
5. **Prompt de Retroalimentación**: Ajusta el tono del tutor según el desempeño (Eufórico $\ge 80\%$, Constructivo $60-79\%$, Empático $< 60\%$).

### 3.3 Sistema de Gamificación
El módulo `agent/progress_tracker.py` gestiona la motivación mediante un sistema de XP (100 XP por lección, 50-100 XP según nota del quiz) y 7 insignias (*badges*) automáticas como *Primer Paso*, *Master del Quiz* y *Constancia*.

---

## 4. Desafíos Encontrados y Soluciones Implementadas

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuario (Browser)
    participant F as Flask App (/api/generate_content)
    participant CG as CourseGenerator
    participant LLM as LLMClient (Gemini API)

    U->>F: Clic en "Generar Unidad X"
    F->>CG: Recupera contexto acumulado (Nombre + Nivel + Curso + Módulo + Unidad previa)
    CG->>LLM: Inyecta Prompt enriquecido con Contexto Hierárquico
    Note over LLM: Evalúa Gemini 2.0 / Fallback Gemma si cuota 429
    LLM-->>CG: Retorna Markdown + Ejercicios + Quiz JSON
    CG-->>F: Guarda unidad en JSON del Curso
    F-->>U: Renderiza HTML dinámico (Lazy Loaded)
```
> **[FIGURA 3] Visualización del pipeline de inyección de contexto**: Inyección de jerarquía contextual para evitar redundancias entre lecciones.

![FIGURA 3: Pipeline de inyección de contexto](data/figures/figura3_pipeline_contexto.png)

### 4.1 Principales Desafíos Resueltos
1. **Deprecación de Identificadores (HTTP 404)**: Actualización a `gemini-2.0-flash`.
2. **Restricciones de Cuota (HTTP 429)**: Conmutación automática multimodelo hacia `gemma-4-26b-a4b-it`.
3. **Parsing JSON Robusto**: Tres patrones de expresiones regulares en cascada como mecanismo de protección ante respuestas envueltas en bloques de código.

---

## 5. Resultados y Cursos de Muestra

Se validó la plataforma mediante la generación de dos rutas de aprendizaje divergentes:

![FIGURA 4: Comparativa de dificultad por perfil](data/figures/figura4_comparativa_dificultad.png)

```mermaid
gantt
    title Comparativa de Mallas Curriculares Generadas por Perfil
    dateFormat  X
    axisFormat %d sem

    section Perfil A: Camila (Principiante - Python)
    M1: Variables y Tipos de Datos     :a1, 0, 2
    M2: Control de Flujo y Listas       :a2, 2, 4
    M3: Manipulación de Datos (Pandas)  :a3, 4, 7
    M4: Modelos ML con Scikit-Learn     :a4, 7, 10

    section Perfil B: Carlos (Intermedio - JavaScript)
    M1: JS Asíncrono y Event Loop      :b1, 0, 2
    M2: Manipulación Avanzada del DOM  :b2, 2, 4
    M3: Componentes y Hooks en React   :b3, 4, 6
    M4: Estado Global y Despliegue     :b4, 6, 8
```
> **[FIGURA 4] Comparativa de niveles de dificultad generados**: Progresión y profundidad temática ajustada automáticamente según el perfil del estudiante.

```json
// Estructura JSON de persistencia de un curso generado (data/samples/sample_python_datascience.json)
{
  "id": "sample_python_ds",
  "title": "Python para Ciencia de Datos",
  "level": "principiante",
  "language": "Python",
  "goal": "data_science",
  "total_weeks": 10,
  "student_name": "Camila",
  "modules": [
    {
      "id": "mod_1",
      "title": "Fundamentos de Python",
      "order": 1,
      "units": [
        {
          "id": "mod_1_unit_1",
          "title": "Variables, Tipos de Datos y Operadores",
          "topics": ["Variables", "int/float/str", "f-strings", "Operadores"],
          "estimated_minutes": 35,
          "content": "## 🎯 ¿Por qué empezar por aquí? ...",
          "quiz": {
            "questions": [
              {
                "id": 1,
                "type": "multiple_choice",
                "question": "¿Qué tipo de dato retorna `10 / 3` en Python?",
                "options": ["int", "float", "str", "double"],
                "correct": 1,
                "explanation": "La división `/` siempre retorna float en Python 3."
              }
            ]
          }
        }
      ]
    }
  ]
}
```
> **[CÓDIGO 2] Estructura JSON de un curso generado**: Estructura utilizada en la vista de cursos de muestra (*Modo Demo*).

---

## 6. Reflexión sobre Capacidades y Limitaciones de los LLM

![FIGURA 5: Balance entre estocasticidad y determinismo](data/figures/figura5_balance_estocasticidad.png)

```mermaid
graph LR
    subgraph Determinismo["Baja Temperatura (0.2 - 0.4)"]
        JSON["Estructura JSON y Malla Curricular"]
        QUIZ["Quizzes y Respuestas Correctas"]
    end

    subgraph Estocasticidad["Alta Temperatura (0.7 - 0.85)"]
        MOTIV["Mensaje de Bienvenida Motivador"]
        ANALOG["Analogías y Lecciones Creativas"]
    end

    Determinismo -->|Garantiza Formato Sin Errores| STABLE["Estabilidad de Software"]
    Estocasticidad -->|Garantiza Empatía y Variedad| ENGAGE["Enganche del Estudiante"]

    style Determinismo fill:#1e3a8a,stroke:#3b82f6,color:#fff
    style Estocasticidad fill:#701a75,stroke:#d946ef,color:#fff
```
> **[FIGURA 5] Balance entre estocasticidad y determinismo**: Estrategia de calibración de temperatura en Gemini según la naturaleza técnica o creativa de la tarea.

---

## 7. Reporte de Contribución Individual

### 7.1 Simón Cardona Yepes
* **Responsabilidades**: Diseño de Ingeniería de Prompts y Motor de Generación (`agent/course_generator.py`).
* **Aportes Clave**: Diseñó las 5 familias de prompts del sistema, ajustó los parámetros de temperatura para equilibrar creatividad y determinismo, y creó los dataset de prueba JSON para los cursos pregenerados de muestra en `data/samples/`.

### 7.2 Santiago José Castilla
* **Responsabilidades**: Arquitectura del Servidor Flask (`app.py`), APIs REST y Configuración de Entorno.
* **Aportes Clave**: Implementó la estructura de rutas de la aplicación web, el manejo de variables de entorno con `.env`, el sistema de carga dinámica (*Lazy Loading*) y coordinó la persistencia de datos y el modo demo.

### 7.3 Juan Miguel Márquez Barón
* **Responsabilidades**: Cliente LLM (`agent/llm_client.py`), Interfaz Frontend (HTML/CSS/JS) y Sistema de Gamificación (`agent/progress_tracker.py`).
* **Aportes Clave**: Desarrolló el cliente unificado con el SDK `google-genai`, implementó la cadena de *fallback* multimodelo ante errores HTTP 429/404, diseñó las plantillas en *Dark Mode* con CSS vanilla y programó la lógica de XP e insignias del usuario.

---

## 8. Referencias

1. **Brown, T., et al.** (2020). *Language Models are Few-Shot Learners*. Advances in Neural Information Processing Systems (NeurIPS), 33, 1877-1901.
2. **Google DeepMind**. (2024). *Gemini 1.5 & 2.0 Technical Documentation and API Reference*. Recuperado de https://ai.google.dev/
3. **Wei, J., et al.** (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*. NeurIPS 2022.
4. **Pallets Projects**. (2024). *Flask Documentation (v3.0.x)*. Recuperado de https://flask.palletsprojects.com/

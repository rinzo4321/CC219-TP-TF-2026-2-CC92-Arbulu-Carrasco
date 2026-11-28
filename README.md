# Detección de Trayectorias de Radicalización en Línea, Extracción de Criptolecto y Evaluación Predictiva de Riesgo en Comunidades Incel

**Curso:** CC219 – Aplicaciones de Data Science (2026-02)  
**Sección:** CC92  
**Repositorio:** `CC219-TP-TF-2026-2-CC92-Arbulu-Carrasco`

---

## 1. Objetivo del Trabajo
Diseñar, entrenar y evaluar un pipeline integral de Ciencia de Datos basado en Minería de Textos, Procesamiento de Lenguaje Natural (NLP longitudinal), aprendizaje automático supervisado y *Explainable AI (XAI)* para analizar la propagación del discurso de odio misógino, extraer automáticamente el criptolecto de comunidades incel y predecir trayectorias de radicalización progresiva (*"spiraling"*) orientadas a la evaluación temprana de riesgos.

### Preguntas de Clasificación y Predicción Respondidas:
1. **Pregunta 1 (Clasificación de Misoginia y Amenazas con Ground Truth Humano):** Clasificación binaria y multiclase de severidad (incluyendo *1. threats, plans to harm and incitement*) sobre el corpus oficial EDOS (SemEval-2023 Task 10), más transferencia *cross-domain* hacia los 8 foros de la manosfera y 9 subreddits de Reddit.
2. **Pregunta 2 (Predicción Longitudinal de Escalamiento / "Spiraling"):** Predicción a nivel de usuario (cohorte de 388 usuarios activos con ≥ 6 publicaciones) usando únicamente la primera mitad de su historial para anticipar si escalará a hostilidad crítica en la segunda mitad.
3. **Pregunta 3 (Clasificación Ideológica y Extracción Automática de Criptolecto):** Clasificación multiclase entre *Incels/Blackpill*, *Red Pill/MGTOW/PUA* y *Comunidades Contraste* (*TheBluePill*, *Feminism*, *ForeverAloneWomen*), aislando automáticamente mediante XAI los neologismos más discriminativos.

---

## 2. Alumnos Participantes
* **Arbulú** — [Completar Nombres y Código de Alumno]
* **Carrasco** — [Completar Nombres y Código de Alumno]

---

## 3. Breve Descripción de los Datasets (37,082 publicaciones consolidadas)
El estudio integra **tres fuentes académicas complementarias** de texto no estructurado y semiestructurado:
1. **Zenodo Manosphere (Ribeiro et al., ICWSM 2021 — DOI: `10.5281/zenodo.4007913`):** 10,118 publicaciones válidas de 3,129 usuarios únicos en los **8 foros** (`incels`, `red_pill_talk`, `love_shy`, `mgtow`, `avfm`, `pua_forum`, `rooshv`, `the_attraction`).
2. **EDOS — SemEval-2023 Task 10 (Kirk et al., ACL 2023 — `rewire-online/edos`):** 19,897 publicaciones de Reddit y Gab con **etiquetas humanas expertas** (binaria sexista/no sexista y 5 categorías incluyendo amenazas e incitación al daño).
3. **Reddit Pill Ideologies (Hugging Face — `steamcyclone/Pill_Ideologies-Post_Titles`):** 7,067 publicaciones de 9 subreddits de ideologías *pill* y contracomunidades (`marriedredpill`, `askMRP`, `PurplePillDebate`, `TheBluePill`, `Feminism`, `ForeverAloneWomen`, etc.).

---

## 4. Estructura del Repositorio
```text
CC219-TP-TF-2026-2-CC92/
├── data/
│   ├── samples/                          # 8 foros originales de Zenodo
│   ├── external/                         # EDOS SemEval-2023 + Reddit Pill Ideologies + VADER
│   ├── manosphere_8forums_processed.csv  # Dataset limpio de 8 foros + scores EDOS
│   ├── edos_processed.csv                # Dataset EDOS preprocesado
│   ├── reddit_pills_processed.csv        # Dataset Reddit Pill Ideologies preprocesado
│   └── user_spiraling_features.csv       # Dataset longitudinal a nivel de usuario (Q2)
├── code/
│   ├── 01_tf_data_consolidation_eda.py   # Consolidación multifuente, limpieza, VADER y EDA (5 figuras)
│   ├── 02_tf_modeling_experiments.py     # Modelización completa Q1, Q2, Q3 y XAI (5 figuras + modelos)
│   ├── 03_colab_large_scale_pipeline.ipynb # Notebook GPU para escalar HateBERT a 100k+ registros
│   ├── 05_streamlit_dashboard.py         # Interfaz gráfica (GUI) interactiva con XAI en vivo
│   └── generate_tf_report_docx.py        # Generador del Informe Final (.docx)
├── models/                               # Modelos serializados (.joblib) para la GUI
├── figures/tf/                           # 10 figuras de alta resolución (300 DPI) + métricas JSON
└── README.md
```

### Cómo ejecutar la Interfaz Gráfica (GUI) en Streamlit:
```bash
streamlit run code/05_streamlit_dashboard.py
```

---

## 5. Conclusiones
Se aplicaron técnicas de Minería de Textos, NLP longitudinal, aprendizaje automático supervisado (Multinomial NB, Logistic Regression balanceada, Linear SVM calibrado, Random Forest, HistGradientBoosting y MLP sobre embeddings TruncatedSVD+VADER) y *Explainable AI* sobre 37,082 publicaciones de tres fuentes académicas. En la detección binaria de misoginia y odio (Test oficial EDOS), **Logistic Regression balanceada** sobre TF-IDF Word+Char alcanzó **82.44% de Accuracy, 77.21% de F1-Macro y 0.8677 de ROC-AUC** (con 70.90% de Recall sobre la clase positiva), mientras que **Linear SVM** alcanzó **84.23% de Accuracy**. En la predicción longitudinal de *spiraling* (388 usuarios activos), **Logistic Regression** logró **74.23% de Accuracy y 0.7468 de ROC-AUC** en prueba, demostrando que las señales tempranas de hostilidad y su pendiente temporal anticipan el escalamiento futuro. En la clasificación ideológica (Q3), **Linear SVM balanceado** alcanzó **74.99% de Accuracy y 72.54% de F1-Macro** (y **Logistic Regression balanceada** 72.59% de F1-Macro), extrayendo automáticamente neologismos clave del criptolecto incel. La principal limitación se observó en la discriminación multiclase fina de amenazas explícitas (41.57% Recall), lo que orienta el trabajo futuro hacia el fine-tuning con GPU de modelos Transformers especializados como **HateBERT** y **DeBERTa-v3** acoplados a redes secuenciales BiLSTM.

---

## 6. Licencia
Este proyecto se distribuye bajo la licencia **MIT License** para el código fuente desarrollado y **Creative Commons Attribution 4.0 International (CC-BY-4.0)** para los datos derivados con fines estrictamente académicos y de investigación.

import os
import re
import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st
from nltk.sentiment.vader import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="Monitor de Radicalización y Discurso de Odio | CC219",
    page_icon="🛡️",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, 'models')
FIG_DIR = os.path.join(BASE_DIR, 'figures', 'tf')
DATA_DIR = os.path.join(BASE_DIR, 'data')

@st.cache_resource
def load_assets():
    edos_bundle = joblib.load(os.path.join(MODEL_DIR, 'edos_risk_models.joblib'))
    ideo_bundle = joblib.load(os.path.join(MODEL_DIR, 'ideology_classifier.joblib'))
    ext_dir = os.path.join(DATA_DIR, 'external')
    import nltk
    nltk.data.path.insert(0, ext_dir)
    sia = SentimentIntensityAnalyzer(lexicon_file='vader_lexicon.txt') if os.path.exists(os.path.join(ext_dir, 'vader_lexicon.txt')) else SentimentIntensityAnalyzer()
    with open(os.path.join(FIG_DIR, 'tf_modeling_results.json'), 'r', encoding='utf-8') as f:
        metrics = json.load(f)
    with open(os.path.join(FIG_DIR, 'eda_summary_stats.json'), 'r', encoding='utf-8') as f:
        eda_stats = json.load(f)
    return edos_bundle, ideo_bundle, sia, metrics, eda_stats

def clean_text(text):
    text = re.sub(r'http\S+|www\.\S+', ' ', str(text))
    text = re.sub(r'<.*?>', ' ', text)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).lower().strip()

st.title("🛡️ Sistema de Evaluación de Riesgo y Radicalización en Comunidades Incel")
st.caption("CC219 – Aplicaciones de Data Science (Trabajo Final) | Minería de Textos, NLP Longitudinal y Explainable AI")

try:
    edos_bundle, ideo_bundle, sia, metrics, eda_stats = load_assets()
except Exception as e:
    st.error(f"Primero ejecute los scripts 01 y 02 para generar los modelos y métricas. Detalle: {e}")
    st.stop()

tab1, tab2, tab3 = st.tabs([
    "🔍 Analizador en Tiempo Real (XAI)",
    "📊 Resultados de Modelización (Q1, Q2, Q3)",
    "🌪️ Explorador de Corpus y Spiraling"
])

# ------------------------------------------------------------------
# TAB 1: ANALIZADOR EN VIVO CON EXPLAINABLE AI
# ------------------------------------------------------------------
with tab1:
    st.subheader("Evaluación Predictiva y Explicabilidad por Términos")
    st.markdown(
        "Ingrese una publicación o comentario (en inglés) para evaluar su nivel de riesgo de misoginia/amenaza, "
        "su afinidad ideológica y los términos clave que explican la predicción."
    )

    sample_options = {
        "Ejemplo 1: Discurso Blackpill / Deshumanización": "It is over for subhuman manlets. Foids only care about chad and hypergamy, blackpill is the only truth.",
        "Ejemplo 2: Conversación Neutral / Soporte": "I started going to the gym and reading more books this year, trying to improve my social confidence step by step.",
        "Ejemplo 3: Hostilidad y Amenaza Implícita": "All these roasties deserve retribution for rejecting ugly men, society should pay for what they did to us."
    }
    choice = st.selectbox("Cargar ejemplo rápido:", ["(Escribir texto propio)"] + list(sample_options.keys()))
    default_txt = sample_options.get(choice, "")
    user_text = st.text_area("Texto a analizar:", value=default_txt, height=130)

    if st.button("Evaluar Publicación", type="primary") and user_text.strip():
        cleaned = clean_text(user_text)
        X_vec = edos_bundle['vectorizer'].transform([cleaned])
        prob_sexist = float(edos_bundle['model'].predict_proba(X_vec)[0, 1])
        pred_cat = edos_bundle['multi_model'].predict(X_vec)[0]

        X_ideo = ideo_bundle['vectorizer'].transform([cleaned])
        pred_ideo = ideo_bundle['model'].predict(X_ideo)[0]
        ideo_probs = ideo_bundle['model'].predict_proba(X_ideo)[0]
        ideo_conf = float(np.max(ideo_probs))

        vader = sia.polarity_scores(cleaned)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Prob. Misoginia / Odio", f"{prob_sexist*100:.1f}%")
        col2.metric("Categoría de Severidad", pred_cat)
        col3.metric("Afinidad Ideológica", f"{pred_ideo} ({ideo_conf*100:.0f}%)")
        col4.metric("Sentimiento VADER", f"{vader['compound']:+.3f}")

        if prob_sexist >= 0.70 or 'threats' in pred_cat.lower():
            st.error("🚨 ALERTA DE ALTO RIESGO: Se detectan patrones compatibles con discurso de odio severo o incitación.")
        elif prob_sexist >= 0.45:
            st.warning("⚠️ RIESGO MODERADO: Presencia de lenguaje ideológico hostil o deshumanizante.")
        else:
            st.success("✅ RIESGO BAJO: No se detectan marcadores críticos de misoginia o amenaza.")

        # Explainable AI: contribuciones de tokens en el modelo lineal interpretable
        st.markdown("#### 🔎 Explicabilidad (Explainable AI — Contribución por Término)")
        wp = edos_bundle['word_pipe']
        tfidf_step = wp.named_steps['tfidf']
        clf_step = wp.named_steps['clf']
        vec_row = tfidf_step.transform([cleaned])
        feat_names = tfidf_step.get_feature_names_out()
        coefs = clf_step.coef_[0]
        nz = vec_row.nonzero()[1]

        if len(nz) > 0:
            contribs = [(feat_names[i], float(vec_row[0, i] * coefs[i])) for i in nz]
            contribs.sort(key=lambda x: abs(x[1]), reverse=True)
            df_xai = pd.DataFrame(contribs[:12], columns=['Término / Bigrama', 'Contribución al Riesgo (Log-Odds)'])
            st.bar_chart(df_xai.set_index('Término / Bigrama'))
        else:
            st.info("No se encontraron términos del vocabulario TF-IDF con peso relevante.")

# ------------------------------------------------------------------
# TAB 2: RESULTADOS DE MODELIZACIÓN
# ------------------------------------------------------------------
with tab2:
    st.subheader("Métricas Comparativas de los Experimentos (Trabajo Final)")
    st.markdown("**Pregunta 1 — Clasificación de Misoginia y Amenazas (Test Oficial EDOS, n = 4,000):**")
    st.dataframe(pd.DataFrame(metrics['Q1_EDOS_Binary']).T, use_container_width=True)

    c1, c2 = st.columns(2)
    c1.image(os.path.join(FIG_DIR, 'tf_06_q1_model_comparison_roc.png'), caption="Comparativa de Modelos y Curvas ROC (Q1)")
    c2.image(os.path.join(FIG_DIR, 'tf_07_q1_confusion_xai.png'), caption="Matriz de Confusión y Explicabilidad XAI (Q1)")

    st.divider()
    st.markdown(f"**Pregunta 2 — Predicción Longitudinal de Escalamiento ('Spiraling', n = {metrics['Q2_Spiraling_Users_Count']} usuarios):**")
    st.dataframe(pd.DataFrame(metrics['Q2_Spiraling_Models']).T, use_container_width=True)
    st.image(os.path.join(FIG_DIR, 'tf_09_q2_spiraling_prediction.png'), caption="Rendimiento 5-Fold CV e Importancia de Señales Tempranas (Q2)")

    st.divider()
    st.markdown("**Pregunta 3 — Clasificación Ideológica y Extracción Automática de Criptolecto:**")
    st.dataframe(pd.DataFrame(metrics['Q3_Ideology_Models']).T, use_container_width=True)
    st.image(os.path.join(FIG_DIR, 'tf_10_q3_ideology_cryptolect_xai.png'), caption="Matriz de Confusión Ideológica y Criptolecto Extraído (Q3)")

# ------------------------------------------------------------------
# TAB 3: EXPLORADOR DEL CORPUS
# ------------------------------------------------------------------
with tab3:
    st.subheader(f"Panorama del Corpus Multifuente ({eda_stats['total_records']:,} publicaciones)")
    st.image(os.path.join(FIG_DIR, 'tf_01_corpus_overview.png'), caption="Volumen del Corpus por Fuente y 8 Foros de la Manosfera")
    c3, c4 = st.columns(2)
    c3.image(os.path.join(FIG_DIR, 'tf_03_manosphere_radicalization_map.png'), caption="Mapa de Radicalización: Criptolecto vs. Negatividad")
    c4.image(os.path.join(FIG_DIR, 'tf_08_crossdomain_transfer_risk.png'), caption="Transferencia Cross-Domain: Riesgo Predicho por Comunidad")
    st.image(os.path.join(FIG_DIR, 'tf_05_spiraling_8forums.png'), caption="Evolución Longitudinal del 'Spiraling' en Usuarios Activos")

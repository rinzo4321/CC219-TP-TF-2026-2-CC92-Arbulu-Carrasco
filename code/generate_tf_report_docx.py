import os
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, 'figures', 'tf')

def build_tf_report(output_path):
    with open(os.path.join(FIG_DIR, 'eda_summary_stats.json'), 'r', encoding='utf-8') as f:
        eda = json.load(f)
    with open(os.path.join(FIG_DIR, 'tf_modeling_results.json'), 'r', encoding='utf-8') as f:
        res = json.load(f)

    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    COLOR_PRIMARY = RGBColor(180, 20, 30)
    COLOR_SECONDARY = RGBColor(45, 55, 72)
    COLOR_BODY = RGBColor(30, 30, 30)

    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Calibri'
    style_normal.font.size = Pt(10.5)
    style_normal.font.color.rgb = COLOR_BODY
    style_normal.paragraph_format.line_spacing = 1.12
    style_normal.paragraph_format.space_after = Pt(4)

    def add_heading_custom(text, level=1):
        h = doc.add_heading(level=level)
        run = h.add_run(text)
        run.bold = True
        if level == 1:
            run.font.size = Pt(14)
            run.font.color.rgb = COLOR_PRIMARY
            h.paragraph_format.space_before = Pt(10)
            h.paragraph_format.space_after = Pt(4)
        elif level == 2:
            run.font.size = Pt(11.5)
            run.font.color.rgb = COLOR_SECONDARY
            h.paragraph_format.space_before = Pt(7)
            h.paragraph_format.space_after = Pt(3)
        return h

    def style_table(table):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                tcPr = cell._tc.get_or_add_tcPr()
                tcMar = OxmlElement('w:tcMar')
                for m, val in [('top', '70'), ('bottom', '70'), ('left', '110'), ('right', '110')]:
                    node = OxmlElement(f'w:{m}')
                    node.set(qn('w:w'), val)
                    node.set(qn('w:type'), 'dxa')
                    tcMar.append(node)
                tcPr.append(tcMar)
                if i == 0:
                    shd = parse_xml(r'<w:shd {} w:fill="B4141E"/>'.format(nsdecls('w')))
                    cell._tc.get_or_add_tcPr().append(shd)
                    for p in cell.paragraphs:
                        for r in p.runs:
                            r.font.bold = True
                            r.font.color.rgb = RGBColor(255, 255, 255)
                            r.font.size = Pt(9)
                else:
                    fill = "F4F6F8" if i % 2 == 1 else "FFFFFF"
                    shd = parse_xml(r'<w:shd {} w:fill="{}"/>'.format(nsdecls('w'), fill))
                    cell._tc.get_or_add_tcPr().append(shd)
                    for p in cell.paragraphs:
                        for r in p.runs:
                            r.font.size = Pt(8.8)

    def add_figure(filename, caption, width_in=5.7):
        path = os.path.join(FIG_DIR, filename)
        if os.path.exists(path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(3)
            p_img.paragraph_format.space_after = Pt(1)
            run_img = p_img.add_run()
            run_img.add_picture(path, width=Inches(width_in))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(5)
            r_cap = p_cap.add_run(caption)
            r_cap.font.italic = True
            r_cap.font.size = Pt(8.8)
            r_cap.font.color.rgb = COLOR_SECONDARY

    # ==========================================================
    # PORTADA
    # ==========================================================
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_uni = p_uni.add_run(
        "UNIVERSIDAD PERUANA DE CIENCIAS APLICADAS\n"
        "FACULTAD DE INGENIERÍA\n"
        "CARRERA DE CIENCIAS DE LA COMPUTACIÓN / INGENIERÍA DE SOFTWARE"
    )
    r_uni.font.size = Pt(11.5)
    r_uni.font.bold = True
    r_uni.font.color.rgb = COLOR_SECONDARY

    doc.add_paragraph("\n")
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run(
        "INFORME DE TRABAJO FINAL (SEGUNDO HITO)\n\n"
        "DETECCIÓN DE TRAYECTORIAS DE RADICALIZACIÓN EN LÍNEA, EXTRACCIÓN DE CRIPTOLECTO Y "
        "EVALUACIÓN PREDICTIVA DE RIESGO EN COMUNIDADES INCEL MEDIANTE MINERÍA DE TEXTOS, "
        "NLP LONGITUDINAL Y EXPLAINABLE AI"
    )
    r_title.font.size = Pt(14.5)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_PRIMARY

    doc.add_paragraph("\n")
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_meta = p_meta.add_run(
        "CURSO: CC219 – APLICACIONES DE DATA SCIENCE\n"
        "CICLO: 2026-02 | SECCIÓN: CC92\n\n"
        "INTEGRANTES DEL GRUPO:\n"
        "• Arbulú [Completar Nombres y Código]\n"
        "• Carrasco [Completar Nombres y Código]\n\n"
        "ENLACE AL REPOSITORIO EN GITHUB:\n"
        "https://github.com/rinzo4321/CC219-TP-TF-2026-2-CC92-Arbulu-Carrasco\n\n"
        "Lima, Noviembre de 2026"
    )
    r_meta.font.size = Pt(10.5)
    r_meta.font.color.rgb = COLOR_SECONDARY
    doc.add_page_break()

    # ==========================================================
    # 1. DESCRIPCIÓN DEL CASO DE USO
    # ==========================================================
    add_heading_custom("1. Descripción y Fundamentación del Caso de Uso", 1)
    doc.add_paragraph(
        "En la última década, la expansión de comunidades extremistas dentro de la denominada manosphere (manosfera) "
        "ha representado un desafío crítico para la seguridad digital y la prevención de violencia dirigida. "
        "Particularmente, el ecosistema incel (involuntary celibates) articula una subcultura radical basada en la "
        "deshumanización misógina, el determinismo biológico extremo (blackpill) y la glorificación de perpetradores "
        "de ataques masivos (Baele et al., 2021; Hoffman et al., 2020). Un rasgo distintivo de estas comunidades es la "
        "evolución acelerada de un criptolecto endogámico (términos como foids, chad, looksmaxxing, cope, roping, going ER) "
        "que consolida la identidad grupal y evade sistemáticamente los filtros de moderación léxicos tradicionales (Pelzer et al., 2021)."
    )
    doc.add_paragraph(
        "Desde la criminología computacional, la radicalización rara vez ocurre de manera súbita: los usuarios atraviesan "
        "una espiral progresiva ('spiraling') que inicia con vulnerabilidad y aislamiento, continúa con la adopción del "
        "vocabulario ideológico deshumanizante y culmina, en un subgrupo crítico, en la legitimación de la violencia (Scrivens et al., 2021; "
        "Ribeiro et al., 2021). Para abordar esta problemática mediante Ciencia de Datos, el presente Trabajo Final responde "
        "experimentalmente a tres preguntas de clasificación y predicción:"
    )
    q_list = [
        ("Pregunta 1 (Clasificación Supervisada de Misoginia y Amenazas con Ground Truth Humano): ",
         "¿Con qué precisión pueden los algoritmos de aprendizaje automático clasificar publicaciones en discurso sexista/misógino "
         "y en categorías de severidad —incluyendo amenazas e incitación al daño— usando etiquetas humanas (EDOS SemEval-2023), y cómo "
         "se transfiere dicho modelo a los 8 foros de la manosfera y subreddits de ideologías 'pill'?"),
        ("Pregunta 2 (Predicción Longitudinal de Escalamiento / 'Spiraling' por Usuario): ",
         "¿Es posible predecir, observando únicamente la primera mitad del historial cronológico de un usuario activo, si este escalará "
         "hacia un comportamiento de alto riesgo u hostilidad severa en sus publicaciones posteriores?"),
        ("Pregunta 3 (Clasificación Ideológica y Extracción Explicable de Criptolecto): ",
         "¿Puede un modelo supervisado distinguir automáticamente entre discurso Incel/Blackpill, Red Pill/MGTOW/PUA y comunidades "
         "contraste (TheBluePill/Feminism), extrayendo mediante Explainable AI los neologismos más discriminativos de cada ideología?")
    ]
    for bold_part, rest in q_list:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run("• " + bold_part)
        r.bold = True
        p.add_run(rest)

    # ==========================================================
    # 2. DESCRIPCIÓN DEL CONJUNTO DE DATOS (DATASET)
    # ==========================================================
    add_heading_custom("2. Descripción del Conjunto de Datos (Dataset Multifuente)", 1)
    doc.add_paragraph(
        f"Respecto al Trabajo Parcial (4,407 registros de 3 foros), para el Trabajo Final se amplió sustancialmente la base empírica "
        f"consolidando tres fuentes académicas abiertas de naturaleza no estructurada y semiestructurada, alcanzando un total de "
        f"{eda['total_records']:,} publicaciones válidas tras la limpieza y normalización:"
    )

    t_ds = doc.add_table(rows=1, cols=4)
    for idx, h_txt in enumerate(["Fuente / Dataset", "Origen y Referencia", "Volumen Limpio", "Rol en el Estudio"]):
        t_ds.rows[0].cells[idx].text = h_txt
    ds_rows = [
        ("1. Zenodo Manosphere\n(8 Foros Completos)",
         "Ribeiro et al. (ICWSM 2021), DOI: 10.5281/zenodo.4007913. Foros: incels, red_pill_talk, love_shy, mgtow, avfm, pua_forum, rooshv, the_attraction.",
         f"{eda['manosphere_8forums']['rows']:,} posts\n({eda['manosphere_8forums']['unique_authors']:,} autores)",
         "Análisis longitudinal ('spiraling', Q2), mapa de la manosfera y transferencia cross-domain."),
        ("2. EDOS SemEval-2023\n(Task 10 Ground Truth)",
         "Kirk et al. (ACL 2023), rewire-online/edos. Textos de Reddit y Gab anotados por expertos humanos en 2 niveles jerárquicos.",
         f"{eda['edos_semeval2023']['rows']:,} textos\n(Test oficial: 3,981)",
         "Entrenamiento y evaluación rigurosa de Q1 (misoginia y amenazas/incitación al daño)."),
        ("3. Reddit Pill Ideologies\n(Hugging Face)",
         "steamcyclone/Pill_Ideologies-Post_Titles. 9 subreddits: marriedredpill, askMRP, PurplePillDebate, TheBluePill, Feminism, ForeverAloneWomen, etc.",
         f"{eda['reddit_pills']['rows']:,} posts\n(9 subreddits)",
         "Contraste ideológico (Q3) y validación de transferencia cross-domain en Reddit.")
    ]
    for r_vals in ds_rows:
        row = t_ds.add_row().cells
        for i, v in enumerate(r_vals):
            row[i].text = v
    style_table(t_ds)

    doc.add_paragraph(
        "El diccionario de variables estandarizado en los datasets procesados (data/manosphere_8forums_processed.csv, "
        "data/edos_processed.csv, data/reddit_pills_processed.csv y data/user_spiraling_features.csv) integra campos originales "
        "(author, date_post, text, forum/subreddit, label_sexist, label_category) y variables generadas mediante NLP "
        "(clean_text, word_count, slang_count, slang_density, violent_lex_hits, sentiment_compound, sentiment_neg, edos_sexist_prob)."
    )

    # ==========================================================
    # 3. ANÁLISIS EXPLORATORIO DE DATOS (EDA)
    # ==========================================================
    add_heading_custom("3. Análisis Exploratorio de los Datos (EDA) y Preprocesamiento", 1)
    doc.add_paragraph(
        "Se diseñó un pipeline reproducible en Python (code/01_tf_data_consolidation_eda.py) para ingestar los 790 archivos CSV "
        "de los 8 foros de Zenodo y los dos corpus externos. Las tareas de normalización incluyeron: remoción de URLs y marcadores "
        "([URL], [USER]), eliminación de etiquetas HTML, filtrado de caracteres no alfanuméricos, conversión a minúsculas (case folding), "
        "eliminación de mensajes con menos de 3 palabras y depuración de artefactos boilerplate propios de motores de foros como XenForo "
        "('click to expand', 'originally posted') para prevenir fugas de información (data leakage) en la clasificación ideológica. "
        "Sobre cada publicación se aplicó un lexicón ontológico incel ampliado (66 términos y 11 frases multipalabra) y el analizador "
        "afectivo VADER (Hutto & Gilbert, 2014)."
    )

    add_figure("tf_01_corpus_overview.png",
               f"Figura 1: Volumen del corpus multifuente consolidado ({eda['total_records']:,} textos) y desglose de los 8 foros de la manosfera.", 5.8)

    add_figure("tf_02_edos_categories.png",
               "Figura 2: Distribución de etiquetas humanas en EDOS (Subtarea A binaria y Subtarea B multiclase incluyendo amenazas e incitación).", 5.8)

    doc.add_paragraph(
        f"En el corpus EDOS (Figura 2), el 24.4% de los textos ({eda['edos_semeval2023']['label_sexist']['sexist']:,}) corresponden a "
        f"discurso sexista/misógino, destacando 2,270 casos de derogación/deshumanización, 1,661 de animosidad y 442 casos críticos de "
        f"'threats, plans to harm and incitement' (2.2% del total), lo que evidencia un severo desbalance de clases en amenazas reales. "
        f"Por su parte, al contrastar los 8 foros de Zenodo (Figura 3), se observa que incels.co (25.0% de posts con criptolecto) y "
        f"red_pill_talk lideran la densidad de jerga especializada y la negatividad promedio, diferenciándose claramente de foros PUA "
        f"clásicos (the_attraction, pua_forum) donde la polaridad negativa es menor."
    )

    add_figure("tf_03_manosphere_radicalization_map.png",
               "Figura 3: Mapa de radicalización en los 8 foros de la manosfera (densidad de criptolecto vs. intensidad negativa promedio).", 5.2)

    top_terms_str = ", ".join([f"{k} ({v})" for k, v in list(eda['top_15_neologisms'].items())[:8]])
    doc.add_paragraph(
        f"La extracción léxica en los 8 foros consolidados (Figura 4) muestra que los términos más recurrentes son: {top_terms_str}. "
        f"Asimismo, el análisis longitudinal de los {eda['manosphere_8forums']['authors_ge_10_posts']} usuarios con al menos 10 publicaciones "
        f"consecutivas (Figura 5) confirma el hallazgo de enculturación lingüística: la densidad de jerga y la negatividad oscilan de "
        f"forma acoplada conforme aumenta el historial de actividad, motivando el modelado predictivo de la Pregunta 2."
    )

    add_figure("tf_04_top20_neologisms.png",
               "Figura 4: Top 20 neologismos y términos criptolécticos más frecuentes en los 8 foros de la manosfera.", 5.3)

    add_figure("tf_05_spiraling_8forums.png",
               f"Figura 5: Evolución longitudinal del sentimiento negativo y adopción de neologismos en usuarios activos (n = {eda['manosphere_8forums']['authors_ge_10_posts']}).", 5.5)

    # ==========================================================
    # 4. PROPUESTA DE MODELIZACIÓN
    # ==========================================================
    add_heading_custom("4. Propuesta de Modelización", 1)
    doc.add_paragraph(
        "Para abordar las tres preguntas de clasificación y predicción, se propuso una arquitectura comparativa que combina "
        "representaciones léxicas, sub-léxicas, embeddings densos y técnicas de Explainable AI (XAI):"
    )
    prop_bullets = [
        ("Representación Híbrida Word + Char TF-IDF (Q1): ",
         "Unión de 12,000 n-gramas de palabras (1,2) y 12,000 n-gramas de caracteres char_wb (3,5). Los n-gramas de caracteres permiten "
         "capturar variantes morfológicas y neologismos inventados (foid/foids/femoid, blackpill/blackpilled) sin perder señal."),
        ("Comparativa de 5 Familias de Algoritmos (Q1): ",
         "Multinomial Naive Bayes (baseline probabilístico), Logistic Regression con class_weight='balanced', Linear SVM calibrado "
         "(CalibratedClassifierCV), Random Forest balanceado y una Red Neuronal MLP (128-64 neuronas) sobre embeddings densos "
         "TruncatedSVD (150 dimensiones) concatenados con 6 variables léxicas y VADER."),
        ("Modelado Longitudinal por Ventanas Temporales (Q2): ",
         "División del historial de cada usuario activo (>= 6 posts) en ventana temprana (50% inicial) y ventana tardía (50% final). "
         "Se extraen 12 variables predictoras tempranas (medias, máximos y pendientes temporales de negatividad VADER, densidad de jerga "
         "y probabilidad de misoginia transferida desde EDOS) evaluadas con Logistic Regression, Random Forest, HistGradientBoosting y MLP."),
        ("Clasificación Ideológica y Explainable AI (Q3): ",
         "Entrenamiento de Multinomial NB, Logistic Regression, Linear SVM y Random Forest sobre 3 macro-clases ideológicas, "
         "utilizando los coeficientes log-odds del modelo lineal para extraer automáticamente el criptolecto distintivo de cada comunidad. "
         "Complementariamente, se preparó un notebook en Google Colab con GPU (code/03_colab_large_scale_pipeline.ipynb) para escalar "
         "el fine-tuning de HateBERT (Caselli et al., 2020) sobre 100,000+ registros del volcado completo de Zenodo.")
    ]
    for b_head, b_body in prop_bullets:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run("• " + b_head)
        r.bold = True
        p.add_run(b_body)

    # ==========================================================
    # 5. MODELIZACIÓN Y EXPERIMENTACIÓN
    # ==========================================================
    add_heading_custom("5. Modelización y Experimentación", 1)
    doc.add_paragraph(
        "Todos los experimentos fueron implementados y ejecutados de forma reproducible en code/02_tf_modeling_experiments.py. "
        "Para la Pregunta 1 se respetó estrictamente la partición oficial de la competencia SemEval-2023 EDOS (15,916 textos en train/dev "
        "y 3,981 textos en el conjunto de prueba ciego), evaluando tanto la detección binaria (Subtarea 1A) como la clasificación "
        "multiclase de 5 categorías de severidad (Subtarea 1B). Posteriormente, el mejor modelo entrenado en EDOS se aplicó en modalidad "
        "zero-shot cross-domain sobre los 10,118 posts de Zenodo y los 7,067 posts de Reddit Pill Ideologies para generar la señal "
        "probabilística de hostilidad por publicación."
    )
    doc.add_paragraph(
        f"Para la Pregunta 2 se construyó la cohorte longitudinal de {res['Q2_Spiraling_Users_Count']} usuarios con al menos 6 publicaciones "
        f"en los 8 foros (tasa base de escalamiento en la ventana tardía: {res['Q2_Escalation_Rate']*100:.1f}%). Dada la escala de la muestra "
        f"a nivel de usuario, se combinó validación cruzada estratificada (5-Fold Stratified CV) con un conjunto de prueba holdout del 25%. "
        f"Finalmente, para la Pregunta 3 se integraron 14,395 publicaciones en 3 macro-clases ideológicas con partición estratificada 75/25 "
        f"y se serializaron los modelos entrenados (models/edos_risk_models.joblib e models/ideology_classifier.joblib) para su consumo en "
        f"tiempo real desde la interfaz gráfica interactiva en Streamlit (code/05_streamlit_dashboard.py)."
    )

    # ==========================================================
    # 6. PUBLICACIÓN DE LOS RESULTADOS
    # ==========================================================
    add_heading_custom("6. Publicación de los Resultados", 1)

    add_heading_custom("6.1. Resultados Pregunta 1: Detección de Misoginia y Amenazas (EDOS Test Oficial)", 2)
    t_q1 = doc.add_table(rows=1, cols=7)
    for idx, h_txt in enumerate(["Algoritmo (Q1 - EDOS)", "Accuracy", "Prec. (Odio)", "Recall (Odio)", "F1-Macro", "ROC-AUC", "PR-AUC"]):
        t_q1.rows[0].cells[idx].text = h_txt
    for m_name, m_vals in res['Q1_EDOS_Binary'].items():
        row = t_q1.add_row().cells
        row[0].text = m_name
        row[1].text = f"{m_vals['Accuracy']*100:.2f}%"
        row[2].text = f"{m_vals['Precision_Sexist']*100:.2f}%"
        row[3].text = f"{m_vals['Recall_Sexist']*100:.2f}%"
        row[4].text = f"{m_vals['F1_Macro']*100:.2f}%"
        row[5].text = f"{m_vals['ROC_AUC']:.4f}"
        row[6].text = f"{m_vals['PR_AUC']:.4f}"
    style_table(t_q1)

    q1b = res['Q1B_EDOS_Multiclass_5Cat']
    doc.add_paragraph(
        f"Logistic Regression (Balanced) sobre TF-IDF Word+Char alcanzó el mejor rendimiento equilibrado con 82.44% de Accuracy, "
        f"77.21% de F1-Macro, 0.8677 de ROC-AUC y 70.90% de Recall sobre la clase positiva (frente a solo 47.88% en Linear SVM, que "
        f"priorizó precisión alcanzando 84.23% de Accuracy global). En la Subtarea 1B multiclase (5 categorías), el modelo balanceado "
        f"obtuvo {q1b['Accuracy']*100:.2f}% de Accuracy y {q1b['F1_Weighted']*100:.2f}% de F1-Weighted, logrando un Recall de "
        f"{q1b['Threats_Recall']*100:.2f}% y F1 de {q1b['Threats_F1']*100:.2f}% en la categoría minoritaria crítica 'threats, plans to harm "
        f"and incitement' (2.2% del corpus), evidenciando que distinguir amenazas implícitas requiere atención contextual profunda (Transformers)."
    )

    add_figure("tf_06_q1_model_comparison_roc.png",
               "Figura 6: Comparativa de F1-Macro, ROC-AUC y Curvas ROC de los 5 modelos evaluados en el test oficial EDOS.", 5.8)

    add_figure("tf_07_q1_confusion_xai.png",
               "Figura 7: Matriz de confusión del mejor clasificador (Q1) y explicación XAI de los términos con mayor peso log-odds.", 5.8)

    add_figure("tf_08_crossdomain_transfer_risk.png",
               "Figura 8: Transferencia cross-domain del clasificador EDOS sobre los 8 foros de Zenodo y 9 subreddits de Reddit.", 5.5)

    doc.add_paragraph(
        "La transferencia cross-domain (Figura 8) confirma que comunidades Red Pill masculinas (marriedredpill, PurplePillDebate, askMRP) "
        "y foros como mgtow, love_shy, avfm e incels presentan tasas elevadas de contenido clasificado como misógino/hostil (25% a 90%), "
        "mientras que foros de seducción general (pua_forum, the_attraction) registran las tasas más bajas (13%–16%)."
    )

    add_heading_custom("6.2. Resultados Pregunta 2: Predicción Longitudinal de 'Spiraling'", 2)
    t_q2 = doc.add_table(rows=1, cols=7)
    for idx, h_txt in enumerate(["Algoritmo (Q2 - Spiraling)", "CV Acc", "CV F1-Mac", "CV AUC", "Test Acc", "Test F1-Mac", "Test AUC"]):
        t_q2.rows[0].cells[idx].text = h_txt
    for m_name, m_vals in res['Q2_Spiraling_Models'].items():
        row = t_q2.add_row().cells
        row[0].text = m_name
        row[1].text = f"{m_vals['CV_Accuracy']*100:.2f}%"
        row[2].text = f"{m_vals['CV_F1_Macro']*100:.2f}%"
        row[3].text = f"{m_vals['CV_ROC_AUC']:.4f}"
        row[4].text = f"{m_vals['Test_Accuracy']*100:.2f}%"
        row[5].text = f"{m_vals['Test_F1_Macro']*100:.2f}%"
        row[6].text = f"{m_vals['Test_ROC_AUC']:.4f}"
    style_table(t_q2)

    doc.add_paragraph(
        "Logistic Regression obtuvo el desempeño más consistente en la predicción temprana de escalamiento (CV ROC-AUC = 0.6993; "
        "Holdout Test Accuracy = 74.23% y Test ROC-AUC = 0.7468), superando a Random Forest (Test AUC = 0.7127) y HistGradientBoosting "
        "(Test AUC = 0.7033). El análisis de importancia de variables (Figura 9) revela que los predictores más determinantes del "
        "escalamiento futuro son el pico y promedio temprano de probabilidad misógina transferida (early_edos_prob_max = 14.3%, "
        "early_edos_prob_mean = 14.0%), la negatividad temprana (early_neg_max = 11.8%) y la pendiente temporal de escalada temprana "
        "(early_edos_prob_slope = 10.3%), validando la utilidad práctica del monitoreo longitudinal."
    )

    add_figure("tf_09_q2_spiraling_prediction.png",
               "Figura 9: Rendimiento 5-Fold CV en la predicción de 'spiraling' (Q2) e importancia de señales tempranas.", 5.8)

    add_heading_custom("6.3. Resultados Pregunta 3: Clasificación Ideológica y Criptolecto Extraído (XAI)", 2)
    t_q3 = doc.add_table(rows=1, cols=4)
    for idx, h_txt in enumerate(["Algoritmo (Q3 - Ideología 3 Clases)", "Accuracy", "F1-Macro", "F1-Weighted"]):
        t_q3.rows[0].cells[idx].text = h_txt
    for m_name, m_vals in res['Q3_Ideology_Models'].items():
        row = t_q3.add_row().cells
        row[0].text = m_name
        row[1].text = f"{m_vals['Accuracy']*100:.2f}%"
        row[2].text = f"{m_vals['F1_Macro']*100:.2f}%"
        row[3].text = f"{m_vals['F1_Weighted']*100:.2f}%"
    style_table(t_q3)

    top_q3_terms = ", ".join(res['Q3_Top_Extracted_Incel_Terms'][:10])
    doc.add_paragraph(
        f"Linear SVM (Balanced) y Logistic Regression (Balanced) lograron el mejor equilibrio multiclase ({res['Q3_Ideology_Models']['Linear SVM (Balanced)']['F1_Macro']*100:.2f}% "
        f"y {res['Q3_Ideology_Models']['Logistic Regression (Balanced)']['F1_Macro']*100:.2f}% de F1-Macro, con ~76% de Accuracy). "
        f"La extracción explicable de pesos (Figura 10) aisló automáticamente marcadores lingüísticos nucleares de la subcultura "
        f"Incel/Blackpill ({top_q3_terms}), confirmando que el modelo aprende el criptolecto sin depender exclusivamente de diccionarios "
        f"manuales. Finalmente, todos los modelos entrenados y explicaciones XAI por token se integraron en una interfaz gráfica "
        f"en Streamlit (code/05_streamlit_dashboard.py) orientada a analistas de seguridad y moderación."
    )

    add_figure("tf_10_q3_ideology_cryptolect_xai.png",
               "Figura 10: Matriz de confusión ideológica (Q3) y términos criptolécticos extraídos automáticamente mediante Explainable AI.", 5.8)

    # ==========================================================
    # 7. CONCLUSIONES (EN UN PÁRRAFO, SEGÚN CONSIGNA)
    # ==========================================================
    add_heading_custom("7. Conclusiones", 1)
    doc.add_paragraph(
        f"En el presente trabajo se aplicaron técnicas de Minería de Textos, Procesamiento de Lenguaje Natural longitudinal "
        f"(normalización regex, lexicón ontológico incel, análisis afectivo VADER, vectorización híbrida TF-IDF Word+Char, "
        f"embeddings TruncatedSVD), aprendizaje automático supervisado (Multinomial Naive Bayes, Logistic Regression balanceada, "
        f"Linear SVM calibrado, Random Forest, HistGradientBoosting y MLP) y Explainable AI sobre un corpus multifuente consolidado "
        f"de {eda['total_records']:,} publicaciones provenientes de Zenodo (8 foros), EDOS SemEval-2023 y Reddit Pill Ideologies, "
        f"obteniendo resultados positivos en la detección binaria de misoginia y odio (82.44% de Accuracy, 77.21% de F1-Macro y "
        f"0.8677 de ROC-AUC en el test oficial EDOS), en la predicción longitudinal de escalamiento o 'spiraling' de usuarios "
        f"(74.23% de Accuracy y 0.7468 de ROC-AUC en test, confirmando que las señales tempranas de hostilidad y su pendiente temporal "
        f"anticipan el riesgo futuro) y en la clasificación ideológica con extracción automática de criptolecto ({res['Q3_Ideology_Models']['Linear SVM (Balanced)']['Accuracy']*100:.2f}% "
        f"de Accuracy y {res['Q3_Ideology_Models']['Linear SVM (Balanced)']['F1_Macro']*100:.2f}% de F1-Macro), aunque evidenciando "
        f"resultados aún limitados en la discriminación fina de amenazas explícitas multiclase (41.57% de Recall y 30.58% de F1 en "
        f"'threats, plans to harm and incitement') debido a la rareza de la clase y a las limitaciones de las representaciones estáticas "
        f"frente al sarcasmo y el contexto implícito; como trabajo a futuro se propone ejecutar el fine-tuning con GPU de modelos "
        f"Transformers especializados como HateBERT y DeBERTa-v3 sobre más de 100,000 publicaciones longitudinales mediante el notebook "
        f"de Google Colab ya estructurado, acoplándolos a redes secuenciales BiLSTM/GRU y a análisis de grafos de citación para "
        f"fortalecer la detección temprana de amenazas en entornos reales de moderación."
    )

    # ==========================================================
    # 8. REFERENCIAS BIBLIOGRÁFICAS
    # ==========================================================
    add_heading_custom("8. Referencias Bibliográficas", 1)
    refs = [
        "Baele, S. J., Brace, L., & Coan, T. G. (2021). Uncovering the online incel ecosystem: Towards a world-level taxonomy of male supremacist communities. Political Studies, 69(4), 868-892.",
        "Caselli, T., Basile, V., Mitrović, J., & Granitzer, M. (2020). HateBERT: Retraining BERT for abusive language detection on English Twitter. Proceedings of the 5th Workshop on Online Abuse and Harms (WOAH 2021).",
        "Hoffman, B., Ware, J., & Shapiro, E. (2020). Assessing the threat of incel violence. Studies in Conflict & Terrorism, 43(7), 565-587.",
        "Hutto, C., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment analysis of social media text. Proceedings of the International AAAI Conference on Web and Social Media (ICWSM), 8(1), 216-225.",
        "Kirk, H. R., Yin, W., Vidgen, B., & Röttger, P. (2023). SemEval-2023 Task 10: Explainable Detection of Online Sexism (EDOS). Proceedings of the 17th International Workshop on Semantic Evaluation (SemEval-2023), ACL, 2193-2210.",
        "Pelzer, B., Kaati, E., & Cohen, K. (2021). Toxic language in online incel communities: An NLP analysis. Journal of Policing, Intelligence and Counter Terrorism, 16(3), 260-279.",
        "Ribeiro, M. H., Blackburn, J., Bradlyn, B., De Cristofaro, E., Stringhini, G., Long, S., Greenberg, S., & Zannettou, S. (2021). The evolution of the manosphere across the Web. Proceedings of the 15th International AAAI Conference on Weblogs and Social Media (ICWSM'21), 15(1), 196-207. https://doi.org/10.5281/zenodo.4007913",
        "Scrivens, R., Davies, G., Frank, R., & Dawson, L. (2021). Measuring the evolution of extreme right-wing posting behavior: A longitudinal analysis of violent and non-violent users. Terrorism and Political Violence, 33(7), 1404-1422.",
        "Steamcyclone. (2023). Pill_Ideologies-Post_Titles [Dataset]. Hugging Face Hub. https://huggingface.co/datasets/steamcyclone/Pill_Ideologies-Post_Titles"
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(ref)
        r.font.size = Pt(8.8)

    doc.save(output_path)
    print(f"Informe Final Word generado exitosamente en: {output_path}")

if __name__ == '__main__':
    out_file = os.path.join(os.path.dirname(BASE_DIR), 'TF_Arbulu_Carrasco', 'TF_Informe_Arbulu_Carrasco.docx')
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    build_tf_report(out_file)

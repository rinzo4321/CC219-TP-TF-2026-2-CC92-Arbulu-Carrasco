import os
import base64

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURES_TF_DIR = os.path.join(BASE_DIR, 'figures', 'tf')
OUTPUT_HTML = os.path.join(BASE_DIR, 'presentation.html')

def get_base64_image(filename):
    path = os.path.join(FIGURES_TF_DIR, filename)
    if os.path.exists(path):
        with open(path, 'rb') as f:
            encoded = base64.b64encode(f.read()).decode('utf-8')
            return f"data:image/png;base64,{encoded}"
    return ""

img_corpus = get_base64_image('tf_01_corpus_overview.png')
img_edos = get_base64_image('tf_02_edos_categories.png')
img_map = get_base64_image('tf_03_manosphere_radicalization_map.png')
img_neo = get_base64_image('tf_04_top20_neologisms.png')
img_spiral = get_base64_image('tf_05_spiraling_8forums.png')
img_q1_roc = get_base64_image('tf_06_q1_model_comparison_roc.png')
img_q1_xai = get_base64_image('tf_07_q1_confusion_xai.png')
img_cross = get_base64_image('tf_08_crossdomain_transfer_risk.png')
img_q2 = get_base64_image('tf_09_q2_spiraling_prediction.png')
img_q3 = get_base64_image('tf_10_q3_ideology_cryptolect_xai.png')

html_content = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Sustentación Trabajo Final: Radicalización Incel, NLP & XAI | CC219</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #090d16;
      --card-bg: rgba(18, 24, 38, 0.78);
      --card-border: rgba(255, 255, 255, 0.08);
      --primary: #ef4444;
      --primary-glow: rgba(239, 68, 68, 0.25);
      --accent: #3b82f6;
      --accent-glow: rgba(59, 130, 246, 0.2);
      --text: #f8fafc;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      --success: #10b981;
      --warning: #f59e0b;
      --purple: #8b5cf6;
      --radius: 14px;
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      overflow: hidden;
      height: 100vh;
      width: 100vw;
      display: flex;
      flex-direction: column;
      background-image:
        radial-gradient(circle at 12% 15%, rgba(239, 68, 68, 0.09) 0%, transparent 40%),
        radial-gradient(circle at 88% 85%, rgba(59, 130, 246, 0.09) 0%, transparent 40%);
    }}

    header {{
      height: 54px;
      padding: 0 2rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid var(--card-border);
      background: rgba(9, 13, 22, 0.88);
      backdrop-filter: blur(12px);
      z-index: 50;
    }}

    .logo-badge {{
      display: flex;
      align-items: center;
      gap: 0.75rem;
      font-weight: 700;
      font-size: 0.92rem;
    }}

    .logo-badge .pill {{
      background: linear-gradient(135deg, #b91c1c, #ef4444);
      color: white;
      padding: 0.22rem 0.6rem;
      border-radius: 6px;
      font-size: 0.72rem;
      font-family: 'JetBrains Mono', monospace;
      font-weight: 600;
    }}

    .deck-meta {{
      font-size: 0.82rem;
      color: var(--text-muted);
      display: flex;
      gap: 1.25rem;
      align-items: center;
    }}

    .progress-bar-container {{
      position: absolute;
      top: 53px;
      left: 0;
      width: 100%;
      height: 3px;
      background: rgba(255, 255, 255, 0.05);
      z-index: 60;
    }}

    .progress-bar {{
      height: 100%;
      width: 7%;
      background: linear-gradient(90deg, #ef4444, #3b82f6, #10b981);
      transition: width 0.35s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 0 0 10px rgba(239, 68, 68, 0.5);
    }}

    main.slides-viewport {{
      flex: 1;
      position: relative;
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 1rem 2rem;
    }}

    .slide {{
      position: absolute;
      width: calc(100% - 4rem);
      max-width: 1380px;
      height: calc(100% - 2rem);
      max-height: 820px;
      opacity: 0;
      pointer-events: none;
      transform: scale(0.96) translateY(12px);
      transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
      display: flex;
      flex-direction: column;
      justify-content: center;
    }}

    .slide.active {{
      opacity: 1;
      pointer-events: all;
      transform: scale(1) translateY(0);
    }}

    .hero-slide {{
      text-align: center;
      max-width: 980px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100%;
    }}

    .badge-hero {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      background: rgba(239, 68, 68, 0.12);
      border: 1px solid rgba(239, 68, 68, 0.3);
      color: #fca5a5;
      padding: 0.38rem 1rem;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
      margin-bottom: 1.25rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}

    h1.hero-title {{
      font-size: 2.85rem;
      line-height: 1.15;
      font-weight: 800;
      letter-spacing: -0.03em;
      margin-bottom: 1.1rem;
      background: linear-gradient(135deg, #ffffff 40%, #94a3b8 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}

    h1.hero-title span.highlight {{
      background: linear-gradient(135deg, #f87171, #ef4444);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}

    p.hero-subtitle {{
      font-size: 1.12rem;
      color: var(--text-muted);
      line-height: 1.55;
      max-width: 820px;
      margin-bottom: 2rem;
    }}

    .meta-cards {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 1rem;
      width: 100%;
      max-width: 860px;
    }}

    .meta-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 0.95rem 1.1rem;
      text-align: left;
    }}

    .meta-card .label {{
      font-size: 0.72rem;
      text-transform: uppercase;
      color: var(--text-dim);
      font-weight: 600;
      letter-spacing: 0.05em;
      margin-bottom: 0.25rem;
    }}

    .meta-card .val {{
      font-size: 0.92rem;
      font-weight: 600;
      color: var(--text);
    }}

    .grid-2col {{
      display: grid;
      grid-template-columns: 1fr 1.15fr;
      gap: 2rem;
      align-items: center;
      height: 100%;
    }}

    .grid-2col-equal {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1.25rem;
      align-items: stretch;
    }}

    .content-col {{
      display: flex;
      flex-direction: column;
      gap: 0.9rem;
    }}

    .visual-col {{
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .image-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: var(--radius);
      padding: 0.85rem;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
      display: flex;
      flex-direction: column;
      align-items: center;
      width: 100%;
    }}

    .image-card img {{
      max-width: 100%;
      max-height: 470px;
      object-fit: contain;
      border-radius: 8px;
      background: #ffffff;
    }}

    .image-card.compact img {{
      max-height: 360px;
    }}

    .image-caption {{
      margin-top: 0.6rem;
      font-size: 0.78rem;
      color: var(--text-dim);
      font-family: 'JetBrains Mono', monospace;
      text-align: center;
    }}

    .tag {{
      display: inline-block;
      padding: 0.22rem 0.62rem;
      border-radius: 6px;
      font-size: 0.75rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      width: fit-content;
    }}
    .tag.primary {{ background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }}
    .tag.blue {{ background: rgba(59, 130, 246, 0.15); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3); }}
    .tag.emerald {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }}
    .tag.purple {{ background: rgba(139, 92, 246, 0.15); color: #c084fc; border: 1px solid rgba(139, 92, 246, 0.3); }}
    .tag.amber {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }}

    h2.slide-title {{
      font-size: 1.95rem;
      font-weight: 800;
      line-height: 1.18;
      letter-spacing: -0.02em;
    }}

    p.lead-text {{
      font-size: 0.98rem;
      color: var(--text-muted);
      line-height: 1.5;
    }}

    .bullet-list {{
      display: flex;
      flex-direction: column;
      gap: 0.65rem;
    }}

    .bullet-item {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      padding: 0.75rem 1rem;
      display: flex;
      align-items: flex-start;
      gap: 0.8rem;
    }}

    .bullet-icon {{
      width: 24px;
      height: 24px;
      border-radius: 6px;
      background: var(--primary-glow);
      color: var(--primary);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 0.8rem;
      flex-shrink: 0;
      margin-top: 2px;
    }}

    .bullet-icon.blue {{ background: var(--accent-glow); color: var(--accent); }}
    .bullet-icon.emerald {{ background: rgba(16, 185, 129, 0.2); color: #34d399; }}
    .bullet-icon.purple {{ background: rgba(139, 92, 246, 0.2); color: #c084fc; }}
    .bullet-icon.amber {{ background: rgba(245, 158, 11, 0.2); color: #fbbf24; }}

    .bullet-text strong {{
      color: var(--text);
      display: block;
      font-size: 0.9rem;
      margin-bottom: 0.1rem;
    }}

    .bullet-text span {{
      color: var(--text-muted);
      font-size: 0.82rem;
      line-height: 1.4;
    }}

    .pipeline-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 0.9rem;
      width: 100%;
      margin: 1rem 0;
    }}

    .pipe-step {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 1.1rem 0.95rem;
      display: flex;
      flex-direction: column;
    }}

    .pipe-step .step-num {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.75rem;
      font-weight: 700;
      color: var(--text-dim);
      margin-bottom: 0.4rem;
    }}

    .pipe-step h3 {{
      font-size: 1rem;
      color: var(--text);
      margin-bottom: 0.35rem;
    }}

    .pipe-step p {{
      font-size: 0.8rem;
      color: var(--text-muted);
      line-height: 1.42;
    }}

    .pipe-badge {{
      display: inline-block;
      margin-top: 0.55rem;
      font-size: 0.7rem;
      font-family: 'JetBrains Mono', monospace;
      padding: 0.15rem 0.45rem;
      border-radius: 4px;
      background: rgba(255, 255, 255, 0.06);
      color: #cbd5e1;
      width: fit-content;
    }}

    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 1rem;
      margin-top: 0.5rem;
    }}

    .kpi-box {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 1rem 0.9rem;
      text-align: center;
    }}

    .kpi-num {{
      font-size: 1.75rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      color: var(--text);
      font-family: 'JetBrains Mono', monospace;
    }}
    .kpi-num.red {{ color: #f87171; }}
    .kpi-num.blue {{ color: #60a5fa; }}
    .kpi-num.green {{ color: #34d399; }}

    .kpi-label {{
      font-size: 0.74rem;
      color: var(--text-muted);
      margin-top: 0.2rem;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }}

    table.data-table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      overflow: hidden;
    }}

    table.data-table th, table.data-table td {{
      padding: 0.55rem 0.85rem;
      text-align: left;
      border-bottom: 1px solid var(--card-border);
      font-size: 0.8rem;
    }}

    table.data-table th {{
      background: rgba(255, 255, 255, 0.04);
      color: var(--text-muted);
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}

    table.data-table tr.highlight-row {{
      background: rgba(239, 68, 68, 0.1);
    }}

    .badge-win {{
      background: rgba(16, 185, 129, 0.2);
      color: #34d399;
      padding: 0.15rem 0.4rem;
      border-radius: 4px;
      font-size: 0.68rem;
      font-weight: 700;
      margin-left: 0.35rem;
    }}

    footer {{
      height: 56px;
      padding: 0 2rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-top: 1px solid var(--card-border);
      background: rgba(9, 13, 22, 0.88);
      backdrop-filter: blur(12px);
      z-index: 50;
    }}

    .slide-counter {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.82rem;
      color: var(--text-muted);
    }}

    .controls {{
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }}

    button.btn-nav {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      color: var(--text);
      padding: 0.45rem 1rem;
      border-radius: 8px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.4rem;
      transition: all 0.2s;
    }}

    button.btn-nav:hover:not(:disabled) {{
      background: rgba(255, 255, 255, 0.1);
      border-color: rgba(255, 255, 255, 0.25);
    }}

    button.btn-nav:disabled {{
      opacity: 0.35;
      cursor: not-allowed;
    }}

    button.btn-primary {{
      background: linear-gradient(135deg, #b91c1c, #ef4444);
      border: none;
    }}
    button.btn-primary:hover:not(:disabled) {{
      box-shadow: 0 0 15px rgba(239, 68, 68, 0.4);
    }}

    .hint {{
      font-size: 0.74rem;
      color: var(--text-dim);
      display: flex;
      align-items: center;
      gap: 0.35rem;
    }}

    .hint kbd {{
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 0.12rem 0.38rem;
      border-radius: 4px;
      font-family: 'JetBrains Mono', monospace;
    }}
  </style>
</head>
<body>

  <header>
    <div class="logo-badge">
      <span class="pill">UPC • CC219</span>
      <span>Aplicaciones de Data Science • Trabajo Final (Hito 2)</span>
    </div>
    <div class="deck-meta">
      <span>Sección CC92</span>
      <span>|</span>
      <span>Arbulú &amp; Carrasco</span>
    </div>
  </header>

  <div class="progress-bar-container">
    <div class="progress-bar" id="progressBar"></div>
  </div>

  <main class="slides-viewport">

    <!-- SLIDE 1: PORTADA -->
    <div class="slide hero-slide active" data-index="1">
      <div class="badge-hero">Exposición Final • Semana 15 • Hito 2</div>
      <h1 class="hero-title">
        Detección de <span class="highlight">Radicalización</span> en Línea, Criptolecto y Riesgo en Comunidades Incel
      </h1>
      <p class="hero-subtitle">
        Evaluación multi-fuente (37,082 publicaciones) con Minería de Textos, NLP longitudinal, transferencia cross-domain, Explainable AI y aplicativo interactivo en Streamlit.
      </p>
      <div class="meta-cards">
        <div class="meta-card">
          <div class="label">Integrantes</div>
          <div class="val">Arbulú • Carrasco</div>
        </div>
        <div class="meta-card">
          <div class="label">Repositorio GitHub</div>
          <div class="val" style="font-family: 'JetBrains Mono', monospace; font-size: 0.78rem;">CC219-TP-TF-2026-2-CC92-Arbulu-Carrasco</div>
        </div>
        <div class="meta-card">
          <div class="label">Fecha</div>
          <div class="val">Noviembre 2026</div>
        </div>
      </div>
    </div>

    <!-- SLIDE 2: PROBLEMA Y ESTADO DEL ARTE -->
    <div class="slide" data-index="2">
      <div class="grid-2col">
        <div class="content-col">
          <span class="tag primary">Problema &amp; Estado del Arte</span>
          <h2 class="slide-title">Criptolecto y Espiral de Radicalización</h2>
          <p class="lead-text">
            Las comunidades incel de la <em>manosphere</em> articulan un lenguaje endogámico deshumanizante para consolidar identidad y evadir filtros léxicos estáticos (Baele et al., 2021; Pelzer et al., 2021).
          </p>
          <div class="bullet-list">
            <div class="bullet-item">
              <div class="bullet-icon">1</div>
              <div class="bullet-text">
                <strong>Evasión mediante Neologismos:</strong>
                <span>Vocablos como <em>foids, blackpill, looksmaxxing, cope, roping, going ER</em> no son capturados por listas de insultos genéricas.</span>
              </div>
            </div>
            <div class="bullet-item">
              <div class="bullet-icon">2</div>
              <div class="bullet-text">
                <strong>Radicalización Progresiva ("Spiraling"):</strong>
                <span>Scrivens et al. (2021) y Ribeiro et al. (2021) evidencian que los usuarios escalan gradualmente desde el aislamiento hasta la fijación violenta.</span>
              </div>
            </div>
            <div class="bullet-item">
              <div class="bullet-icon">3</div>
              <div class="bullet-text">
                <strong>Brecha en Moderación:</strong>
                <span>Los sistemas reactivos analizan mensajes aislados; nuestra propuesta modela la trayectoria histórica y explica las predicciones (XAI).</span>
              </div>
            </div>
          </div>
        </div>
        <div class="visual-col">
          <div class="image-card" style="padding: 2rem;">
            <div style="font-size: 3.2rem; margin-bottom: 0.85rem;">🌪️ ➡️ 🛡️</div>
            <h3 style="font-size: 1.25rem; margin-bottom: 0.75rem; text-align: center;">Del Discurso Pasivo al Riesgo Crítico</h3>
            <div class="bullet-list" style="width: 100%;">
              <div class="bullet-item">
                <div class="bullet-icon blue">F1</div>
                <div class="bullet-text"><strong>Vulnerabilidad:</strong><span>Aislamiento, depresión y búsqueda de soporte.</span></div>
              </div>
              <div class="bullet-item">
                <div class="bullet-icon amber">F2</div>
                <div class="bullet-text"><strong>Aculturación Léxica:</strong><span>Adopción de <em>blackpill</em> y deshumanización (<em>foids/chad</em>).</span></div>
              </div>
              <div class="bullet-item">
                <div class="bullet-icon">F3</div>
                <div class="bullet-text"><strong>Fijación Violenta:</strong><span>Nihilismo extremo, amenazas e incitación al daño.</span></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 3: LAS 3 PREGUNTAS DE CLASIFICACIÓN Y PREDICCIÓN -->
    <div class="slide" data-index="3">
      <div class="content-col" style="max-width: 1150px; margin: 0 auto; width: 100%;">
        <span class="tag blue">Objetivos Analíticos</span>
        <h2 class="slide-title">Tres Preguntas de Clasificación y Predicción</h2>
        <p class="lead-text">
          Cada pregunta se responde experimentalmente con métricas cuantitativas y validación cruzada o test oficial ciego:
        </p>

        <div class="kpi-row" style="margin-top: 1rem; grid-template-columns: repeat(3, 1fr);">
          <div class="kpi-box" style="text-align: left; padding: 1.35rem;">
            <span class="tag primary" style="margin-bottom: 0.6rem;">Pregunta 1</span>
            <h3 style="font-size: 1.05rem; margin-bottom: 0.5rem;">Clasificación de Misoginia y Amenazas (EDOS)</h3>
            <p style="font-size: 0.83rem; color: var(--text-muted); line-height: 1.5;">
              ¿Con qué precisión se clasifica el sexismo/odio binario y las 5 categorías de severidad (incluyendo <em>threats &amp; incitement</em>) con <strong>etiquetas humanas reales</strong> y transferencia a los 8 foros?
            </p>
          </div>
          <div class="kpi-box" style="text-align: left; padding: 1.35rem;">
            <span class="tag amber" style="margin-bottom: 0.6rem;">Pregunta 2</span>
            <h3 style="font-size: 1.05rem; margin-bottom: 0.5rem;">Predicción Longitudinal de "Spiraling"</h3>
            <p style="font-size: 0.83rem; color: var(--text-muted); line-height: 1.5;">
              Observando únicamente el <strong>50% inicial del historial</strong> de un usuario activo (≥ 6 posts), ¿podemos predecir si escalará a hostilidad crítica en su segunda mitad?
            </p>
          </div>
          <div class="kpi-box" style="text-align: left; padding: 1.35rem;">
            <span class="tag emerald" style="margin-bottom: 0.6rem;">Pregunta 3</span>
            <h3 style="font-size: 1.05rem;">Clasificación Ideológica y Criptolecto (XAI)</h3>
            <p style="font-size: 0.83rem; color: var(--text-muted); line-height: 1.5;">
              ¿Puede un modelo distinguir entre <em>Incels/Blackpill</em>, <em>Red Pill/MGTOW/PUA</em> y <em>Comunidades Contraste</em>, extrayendo automáticamente su jerga?
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 4: CORPUS MULTIFUENTE CONSOLIDADO (37,082 TEXTOS) -->
    <div class="slide" data-index="4">
      <div class="grid-2col">
        <div class="content-col">
          <span class="tag emerald">Expansión de Datos • TF</span>
          <h2 class="slide-title">Corpus Multifuente: 37,082 Publicaciones</h2>
          <p class="lead-text">
            Ampliamos el dataset del Parcial (4,407 posts) integrando tres fuentes académicas abiertas:
          </p>
          <div class="kpi-row">
            <div class="kpi-box">
              <div class="kpi-num red">19,897</div>
              <div class="kpi-label">EDOS SemEval-2023 (Ground Truth)</div>
            </div>
            <div class="kpi-box">
              <div class="kpi-num blue">10,118</div>
              <div class="kpi-label">Zenodo 8 Foros (3,129 autores)</div>
            </div>
            <div class="kpi-box">
              <div class="kpi-num green">7,067</div>
              <div class="kpi-label">Reddit Pills (9 subreddits)</div>
            </div>
          </div>
          <div class="bullet-list">
            <div class="bullet-item">
              <div class="bullet-icon emerald">✓</div>
              <div class="bullet-text">
                <strong>Etiquetas Humanas + Trayectorias + Contraste:</strong>
                <span>EDOS aporta anotación experta de amenazas; Zenodo aporta secuencias de usuario en 8 foros; Hugging Face aporta grupos contraste (<em>TheBluePill, Feminism</em>).</span>
              </div>
            </div>
          </div>
        </div>
        <div class="visual-col">
          <div class="image-card">
            <img src="{img_corpus}" alt="Volumen del Corpus Multifuente">
            <div class="image-caption">Figura 1: Consolidación de las 3 fuentes y desglose de los 8 foros de Zenodo.</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 5: PIPELINE NLP Y FEATURE ENGINEERING -->
    <div class="slide" data-index="5">
      <div class="content-col" style="max-width: 1200px; margin: 0 auto; width: 100%; text-align: center;">
        <span class="tag purple" style="margin: 0 auto;">Metodología NLP</span>
        <h2 class="slide-title">Pipeline de Preprocesamiento y Representación Textual</h2>
        <p class="lead-text">
          Procesamiento reproducible de texto no estructurado (<code>01_tf_data_consolidation_eda.py</code> &amp; <code>02_tf_modeling_experiments.py</code>):
        </p>

        <div class="pipeline-grid">
          <div class="pipe-step">
            <div class="step-num">ETAPA 01</div>
            <h3>🧹 Limpieza &amp; Anti-Leakage</h3>
            <p>Regex para URLs, HTML y ruido; filtrado de textos &lt; 3 palabras; depuración de boilerplate de foros (<em>"click to expand"</em>).</p>
            <span class="pipe-badge">Regex • Anti-Leakage</span>
          </div>
          <div class="pipe-step">
            <div class="step-num">ETAPA 02</div>
            <h3>📖 Ontología &amp; VADER</h3>
            <p>66 neologismos + 11 frases incel (<em>going er, saint elliot</em>) y puntaje afectivo continuo VADER calibrado para redes sociales.</p>
            <span class="pipe-badge">Lexicon • VADER</span>
          </div>
          <div class="pipe-step">
            <div class="step-num">ETAPA 03</div>
            <h3>📐 TF-IDF Híbrido + SVD</h3>
            <p>Unión de 12k n-gramas de palabra (1,2) + 12k n-gramas de carácter <code>char_wb</code> (3,5) + embeddings densos TruncatedSVD (150d).</p>
            <span class="pipe-badge">Word+Char • SVD</span>
          </div>
          <div class="pipe-step">
            <div class="step-num">ETAPA 04</div>
            <h3>🔎 Modelado &amp; XAI</h3>
            <p>Comparativa de 5 familias de algoritmos con balanceo de clases, extracción de pesos log-odds y despliegue en Streamlit.</p>
            <span class="pipe-badge">ML • Explainable AI</span>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 6: EDA 1 - EDOS & MAPA DE LA MANOSFERA -->
    <div class="slide" data-index="6">
      <div class="content-col" style="width: 100%;">
        <span class="tag primary">EDA Ampliado • Parte 1</span>
        <h2 class="slide-title">Categorías de Severidad (EDOS) y Mapa de los 8 Foros</h2>
        <div class="grid-2col-equal" style="margin-top: 0.5rem;">
          <div class="image-card compact">
            <img src="{img_edos}" alt="Distribución de categorías EDOS">
            <div class="image-caption">EDOS: 24.4% sexista; 442 casos críticos de amenazas e incitación (2.2%).</div>
          </div>
          <div class="image-card compact">
            <img src="{img_map}" alt="Mapa de Radicalización en 8 Foros">
            <div class="image-caption">incels (25.0% jerga) y red_pill_talk lideran el uso de criptolecto y negatividad.</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 7: EDA 2 - NEOLOGISMOS Y SPIRALING -->
    <div class="slide" data-index="7">
      <div class="content-col" style="width: 100%;">
        <span class="tag primary">EDA Ampliado • Parte 2</span>
        <h2 class="slide-title">Criptolecto Dominante y Trayectoria Longitudinal ("Spiraling")</h2>
        <div class="grid-2col-equal" style="margin-top: 0.5rem;">
          <div class="image-card compact">
            <img src="{img_neo}" alt="Top 20 Neologismos">
            <div class="image-caption">Top neologismos: incel (440), chad (308), alpha (170), mgtow (169), foids (158).</div>
          </div>
          <div class="image-card compact">
            <img src="{img_spiral}" alt="Espiral de Radicalización en 8 Foros">
            <div class="image-caption">Evolución de negatividad y jerga en 184 usuarios activos (&ge; 10 posts).</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 8: INSIGHT PRINCIPAL -->
    <div class="slide" data-index="8">
      <div class="content-col" style="max-width: 1100px; margin: 0 auto; width: 100%; text-align: center;">
        <span class="tag amber" style="margin: 0 auto;">Hallazgo Central</span>
        <h2 class="slide-title" style="font-size: 2.3rem;">
          El <span style="background: linear-gradient(135deg, #fbbf24, #ef4444); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Insight Principal</span> del Estudio
        </h2>
        <div style="background: linear-gradient(135deg, rgba(239, 68, 68, 0.12), rgba(59, 130, 246, 0.12)); border: 1px solid rgba(255, 255, 255, 0.15); border-radius: 16px; padding: 1.4rem 1.8rem; text-align: left;">
          <div style="font-size: 0.8rem; font-family: 'JetBrains Mono', monospace; color: #fbbf24; text-transform: uppercase; margin-bottom: 0.4rem; font-weight: 700;">
            ⚡ Causalidad Temporal y Señal Temprana
          </div>
          <div style="font-size: 1.35rem; font-weight: 800; line-height: 1.4; color: #ffffff;">
            "La adopción del <span style="color: #60a5fa;">criptolecto endogámico</span> y los picos tempranos de hostilidad misógina <span style="color: #f87171;">preceden y anticipan</span> el escalamiento hacia conductas de alto riesgo."
          </div>
        </div>
        <div class="grid-2col-equal" style="text-align: left; margin-top: 0.5rem;">
          <div class="bullet-item" style="padding: 1.15rem;">
            <div class="bullet-icon">❌</div>
            <div class="bullet-text">
              <strong>Moderación Reactiva Tradicional</strong>
              <span>Espera amenazas explícitas (2.2% del corpus EDOS). Cuando se detectan, la fijación violenta ya está consolidada.</span>
            </div>
          </div>
          <div class="bullet-item" style="padding: 1.15rem; border-color: rgba(16, 185, 129, 0.35);">
            <div class="bullet-icon emerald">✔️</div>
            <div class="bullet-text">
              <strong>Evaluación Predictiva Longitudinal</strong>
              <span>Medir la probabilidad misógina máxima temprana (<code>early_edos_prob_max</code>) y su pendiente temporal permite anticipar el <em>spiraling</em> con <strong>0.747 de ROC-AUC</strong>.</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 9: RESULTADOS PREGUNTA 1 -->
    <div class="slide" data-index="9">
      <div class="grid-2col">
        <div class="content-col">
          <span class="tag blue">Resultados • Pregunta 1</span>
          <h2 class="slide-title">Detección de Misoginia (Test Oficial EDOS)</h2>
          <p class="lead-text">Evaluación ciega sobre 3,981 textos etiquetados por humanos:</p>
          <table class="data-table">
            <thead>
              <tr>
                <th>Modelo (Word+Char TF-IDF)</th>
                <th>Acc</th>
                <th>Recall</th>
                <th>F1-Mac</th>
                <th>AUC</th>
              </tr>
            </thead>
            <tbody>
              <tr class="highlight-row">
                <td><strong>Logistic Reg. (Balanced)</strong><span class="badge-win">MEJOR</span></td>
                <td>82.44%</td>
                <td><strong>70.90%</strong></td>
                <td><strong>77.21%</strong></td>
                <td><strong>0.8677</strong></td>
              </tr>
              <tr>
                <td>Linear SVM (Calibrated)</td>
                <td><strong>84.23%</strong></td>
                <td>47.88%</td>
                <td>74.92%</td>
                <td>0.8634</td>
              </tr>
              <tr>
                <td>Random Forest (Balanced)</td>
                <td>81.19%</td>
                <td>64.50%</td>
                <td>74.99%</td>
                <td>0.8602</td>
              </tr>
              <tr>
                <td>Multinomial Naive Bayes</td>
                <td>82.74%</td>
                <td>47.68%</td>
                <td>73.27%</td>
                <td>0.8272</td>
              </tr>
              <tr>
                <td>MLP Neural Net (SVD+VADER)</td>
                <td>81.41%</td>
                <td>39.42%</td>
                <td>69.67%</td>
                <td>0.7882</td>
              </tr>
            </tbody>
          </table>
          <div class="bullet-item">
            <div class="bullet-icon">⚠️</div>
            <div class="bullet-text">
              <strong>Subtarea 1B Multiclase (5 Categorías):</strong>
              <span>70.94% Acc / 73.17% F1-Weighted, con 41.57% Recall en <em>Threats &amp; Incitement</em> (clase crítica minoritaria del 2.2%).</span>
            </div>
          </div>
        </div>
        <div class="visual-col">
          <div class="image-card">
            <img src="{img_q1_roc}" alt="Comparativa Q1 y Curvas ROC">
            <div class="image-caption">Figura 6: Comparativa F1-Macro vs ROC-AUC y curvas ROC en EDOS Test.</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 10: XAI Y TRANSFERENCIA CROSS-DOMAIN -->
    <div class="slide" data-index="10">
      <div class="content-col" style="width: 100%;">
        <span class="tag purple">Explainable AI &amp; Cross-Domain</span>
        <h2 class="slide-title">Explicabilidad (Q1) y Transferencia a 17 Comunidades</h2>
        <div class="grid-2col-equal" style="margin-top: 0.5rem;">
          <div class="image-card compact">
            <img src="{img_q1_xai}" alt="Matriz de confusión y XAI Q1">
            <div class="image-caption">Matriz de Confusión y pesos log-odds: el modelo captura términos discriminativos reales.</div>
          </div>
          <div class="image-card compact">
            <img src="{img_cross}" alt="Transferencia Cross-Domain">
            <div class="image-caption">Transferencia zero-shot: marriedredpill, PurplePillDebate, mgtow e incels lideran el riesgo.</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 11: RESULTADOS PREGUNTA 2 -->
    <div class="slide" data-index="11">
      <div class="grid-2col">
        <div class="content-col">
          <span class="tag amber">Resultados • Pregunta 2</span>
          <h2 class="slide-title">Predicción Longitudinal de "Spiraling"</h2>
          <p class="lead-text">Cohorte de 388 usuarios activos (&ge; 6 posts; 47.9% tasa de escalamiento):</p>
          <table class="data-table">
            <thead>
              <tr>
                <th>Modelo Longitudinal</th>
                <th>CV AUC</th>
                <th>Test Acc</th>
                <th>Test F1-M</th>
                <th>Test AUC</th>
              </tr>
            </thead>
            <tbody>
              <tr class="highlight-row">
                <td><strong>Logistic Regression</strong><span class="badge-win">MEJOR</span></td>
                <td><strong>0.6993</strong></td>
                <td><strong>74.23%</strong></td>
                <td><strong>73.68%</strong></td>
                <td><strong>0.7468</strong></td>
              </tr>
              <tr>
                <td>Random Forest</td>
                <td>0.6644</td>
                <td>67.01%</td>
                <td>66.84%</td>
                <td>0.7127</td>
              </tr>
              <tr>
                <td>HistGradientBoosting</td>
                <td>0.6683</td>
                <td>65.98%</td>
                <td>65.85%</td>
                <td>0.7033</td>
              </tr>
              <tr>
                <td>MLP Neural Network</td>
                <td>0.6302</td>
                <td>62.89%</td>
                <td>62.69%</td>
                <td>0.6441</td>
              </tr>
            </tbody>
          </table>
          <div class="bullet-item">
            <div class="bullet-icon amber">★</div>
            <div class="bullet-text">
              <strong>Señales Tempranas Más Predictivas:</strong>
              <span><code>early_edos_prob_max</code> (14.3%), <code>early_edos_prob_mean</code> (14.0%), <code>early_neg_max</code> (11.8%) y la pendiente temporal <code>early_edos_prob_slope</code> (10.3%).</span>
            </div>
          </div>
        </div>
        <div class="visual-col">
          <div class="image-card">
            <img src="{img_q2}" alt="Predicción de Spiraling Q2">
            <div class="image-caption">Figura 9: Rendimiento 5-Fold CV e importancia de variables tempranas (XAI).</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 12: RESULTADOS PREGUNTA 3 -->
    <div class="slide" data-index="12">
      <div class="grid-2col">
        <div class="content-col">
          <span class="tag emerald">Resultados • Pregunta 3</span>
          <h2 class="slide-title">Clasificación Ideológica y Criptolecto (XAI)</h2>
          <p class="lead-text">Clasificación multiclase sobre 14,395 textos sin artefactos de foro (anti-leakage):</p>
          <table class="data-table">
            <thead>
              <tr>
                <th>Algoritmo (3 Ideologías)</th>
                <th>Accuracy</th>
                <th>F1-Macro</th>
                <th>F1-Weighted</th>
              </tr>
            </thead>
            <tbody>
              <tr class="highlight-row">
                <td><strong>Linear SVM (Balanced)</strong><span class="badge-win">MEJOR</span></td>
                <td>74.99%</td>
                <td><strong>72.54%</strong></td>
                <td><strong>75.03%</strong></td>
              </tr>
              <tr>
                <td>Logistic Regression (Balanced)</td>
                <td>74.58%</td>
                <td><strong>72.59%</strong></td>
                <td>74.81%</td>
              </tr>
              <tr>
                <td>Multinomial Naive Bayes</td>
                <td><strong>75.58%</strong></td>
                <td>70.93%</td>
                <td>74.47%</td>
              </tr>
              <tr>
                <td>Random Forest (Balanced)</td>
                <td>63.60%</td>
                <td>62.49%</td>
                <td>64.08%</td>
              </tr>
            </tbody>
          </table>
          <div class="bullet-item">
            <div class="bullet-icon emerald">🔎</div>
            <div class="bullet-text">
              <strong>Criptolecto Extraído Automáticamente:</strong>
              <span><em>chad, foids, chads, jfl, cucks, cope, good looking, love shy, curries</em> emergen sin diccionarios manuales.</span>
            </div>
          </div>
        </div>
        <div class="visual-col">
          <div class="image-card">
            <img src="{img_q3}" alt="Clasificación Ideológica Q3 y Criptolecto">
            <div class="image-caption">Figura 10: Matriz de confusión ideológica y términos criptolécticos extraídos.</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SLIDE 13: APLICATIVO GUI EN STREAMLIT -->
    <div class="slide" data-index="13">
      <div class="content-col" style="max-width: 1120px; margin: 0 auto; width: 100%; text-align: center;">
        <span class="tag blue" style="margin: 0 auto;">Desarrollo del Aplicativo (GUI)</span>
        <h2 class="slide-title">Dashboard Interactivo para Stakeholders en Streamlit</h2>
        <p class="lead-text">
          Implementado en <code>code/05_streamlit_dashboard.py</code> consumiendo los modelos serializados (<code>.joblib</code>) para evaluación en tiempo real:
        </p>

        <div class="kpi-row" style="margin: 1.5rem 0;">
          <div class="kpi-box" style="text-align: left; padding: 1.35rem;">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">🔍</div>
            <h3 style="font-size: 1.02rem; margin-bottom: 0.35rem;">Tab 1: Analizador XAI en Vivo</h3>
            <p style="font-size: 0.82rem; color: var(--text-muted); line-height: 1.5;">
              Evalúa cualquier texto nuevo calculando probabilidad de odio, categoría de severidad, afinidad ideológica, puntaje VADER y un <strong>gráfico de contribución por término (Log-Odds)</strong>.
            </p>
          </div>
          <div class="kpi-box" style="text-align: left; padding: 1.35rem;">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">📊</div>
            <h3 style="font-size: 1.02rem; margin-bottom: 0.35rem;">Tab 2: Métricas Q1, Q2 y Q3</h3>
            <p style="font-size: 0.82rem; color: var(--text-muted); line-height: 1.5;">
              Tablas comparativas interactivas, curvas ROC, matrices de confusión e importancia de señales tempranas del modelo de <em>spiraling</em>.
            </p>
          </div>
          <div class="kpi-box" style="text-align: left; padding: 1.35rem;">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">🌪️</div>
            <h3 style="font-size: 1.02rem; margin-bottom: 0.35rem;">Tab 3: Explorador de Corpus</h3>
            <p style="font-size: 0.82rem; color: var(--text-muted); line-height: 1.5;">
              Mapa de radicalización de los 8 foros, transferencia <em>cross-domain</em> a Reddit y evolución longitudinal de usuarios activos.
            </p>
          </div>
        </div>

        <div style="background: rgba(0,0,0,0.45); border: 1px solid var(--card-border); border-radius: 10px; padding: 0.85rem 1.25rem; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; color: #93c5fd;">
          $ streamlit run code/05_streamlit_dashboard.py
        </div>
      </div>
    </div>

    <!-- SLIDE 14: CONCLUSIONES Y TRABAJO A FUTURO -->
    <div class="slide" data-index="14">
      <div class="content-col" style="max-width: 1120px; margin: 0 auto; width: 100%;">
        <span class="tag primary">Conclusiones &amp; Discusión Crítica</span>
        <h2 class="slide-title">Balance de Resultados y Trabajo a Futuro</h2>
        <div class="grid-2col-equal" style="margin-top: 0.75rem;">
          <div class="bullet-list">
            <div class="bullet-item">
              <div class="bullet-icon emerald">✓</div>
              <div class="bullet-text">
                <strong>Logros Cuantitativos Validados:</strong>
                <span><strong>82.44% Acc / 0.8677 ROC-AUC</strong> en EDOS (Q1); <strong>74.23% Acc / 0.7468 AUC</strong> prediciendo <em>spiraling</em> longitudinal (Q2); y <strong>75% Acc</strong> aislando criptolecto incel sin diccionarios manuales (Q3).</span>
              </div>
            </div>
            <div class="bullet-item">
              <div class="bullet-icon">!</div>
              <div class="bullet-text">
                <strong>Limitación Honesta Detectada:</strong>
                <span>En la Subtarea 1B multiclase, la categoría <em>Threats &amp; Incitement</em> (2.2%) obtuvo <strong>41.57% Recall</strong>, evidenciando el techo de TF-IDF ante amenazas implícitas y sarcasmo.</span>
              </div>
            </div>
          </div>
          <div class="bullet-list">
            <div class="bullet-item">
              <div class="bullet-icon purple">🚀</div>
              <div class="bullet-text">
                <strong>Trabajo a Futuro (Hacia Producción):</strong>
                <span>Ejecutar el notebook GPU ya preparado (<code>03_colab_large_scale_pipeline.ipynb</code>) para fine-tuning de <strong>HateBERT / DeBERTa-v3</strong> sobre +100k posts de Zenodo, acoplado a redes <strong>BiLSTM/GRU</strong> y grafos de citación entre usuarios.</span>
              </div>
            </div>
            <div class="bullet-item" style="border-color: rgba(239, 68, 68, 0.35); background: rgba(239, 68, 68, 0.08);">
              <div class="bullet-icon">🎓</div>
              <div class="bullet-text">
                <strong>¡Muchas gracias por su atención!</strong>
                <span>Equipo: Arbulú &amp; Carrasco | Repositorio: <code>CC219-TP-TF-2026-2-CC92-Arbulu-Carrasco</code></span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

  </main>

  <footer>
    <div class="slide-counter">
      Slide <span id="currentSlideNum">1</span> de <span id="totalSlidesNum">14</span>
    </div>
    <div class="controls">
      <div class="hint">
        Navega con <kbd>&larr;</kbd> <kbd>&rarr;</kbd> o <kbd>Espacio</kbd> | Pantalla completa <kbd>F</kbd>
      </div>
      <button class="btn-nav" id="btnPrev" onclick="changeSlide(-1)">&larr; Anterior</button>
      <button class="btn-nav btn-primary" id="btnNext" onclick="changeSlide(1)">Siguiente &rarr;</button>
    </div>
  </footer>

  <script>
    let currentSlide = 1;
    const slides = document.querySelectorAll('.slide');
    const totalSlides = slides.length;
    const progressBar = document.getElementById('progressBar');
    const currentSlideNum = document.getElementById('currentSlideNum');
    const totalSlidesNum = document.getElementById('totalSlidesNum');
    const btnPrev = document.getElementById('btnPrev');
    const btnNext = document.getElementById('btnNext');

    totalSlidesNum.innerText = totalSlides;

    function updateSlide() {{
      slides.forEach((slide, idx) => {{
        slide.classList.toggle('active', (idx + 1) === currentSlide);
      }});
      currentSlideNum.innerText = currentSlide;
      progressBar.style.width = ((currentSlide / totalSlides) * 100) + '%';
      btnPrev.disabled = currentSlide === 1;
      btnNext.disabled = currentSlide === totalSlides;
    }}

    function changeSlide(direction) {{
      const nextSlide = currentSlide + direction;
      if (nextSlide >= 1 && nextSlide <= totalSlides) {{
        currentSlide = nextSlide;
        updateSlide();
      }}
    }}

    document.addEventListener('keydown', (e) => {{
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {{
        e.preventDefault();
        changeSlide(1);
      }} else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{
        e.preventDefault();
        changeSlide(-1);
      }} else if (e.key === 'Home') {{
        e.preventDefault();
        currentSlide = 1;
        updateSlide();
      }} else if (e.key === 'End') {{
        e.preventDefault();
        currentSlide = totalSlides;
        updateSlide();
      }} else if (e.key === 'f' || e.key === 'F') {{
        if (!document.fullscreenElement) {{
          document.documentElement.requestFullscreen().catch(() => {{}});
        }} else {{
          document.exitFullscreen().catch(() => {{}});
        }}
      }}
    }});

    updateSlide();
  </script>
</body>
</html>
'''

with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"Presentacion Final HTML generada exitosamente en: {OUTPUT_HTML}")

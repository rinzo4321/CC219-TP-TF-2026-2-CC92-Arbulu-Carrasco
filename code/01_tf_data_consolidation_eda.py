import os
import glob
import re
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
SAMPLES_DIR = os.path.join(DATA_DIR, 'samples')
EXT_DIR = os.path.join(DATA_DIR, 'external')
FIG_DIR = os.path.join(BASE_DIR, 'figures', 'tf')
os.makedirs(FIG_DIR, exist_ok=True)

# ------------------------------------------------------------------
# 1. Funciones de limpieza y lexicón ontológico incel/manosfera
# ------------------------------------------------------------------
INCEL_LEXICON = {
    'ideology_dehumanization': [
        'blackpill', 'blackpilled', 'redpill', 'redpilled', 'bluepill', 'bluepilled',
        'hypergamy', 'subhuman', 'incel', 'incels', 'inceldom', 'femoid', 'femoids',
        'foid', 'foids', 'roastie', 'roasties', 'becky', 'stacy', 'stacies',
        'chad', 'chads', 'normie', 'normies', 'betabux', 'betabuxx', 'cuck', 'cucks',
        'simps', 'simp', 'awalt', 'mgtow', 'manosphere', 'alpha', 'beta', 'soyboy'
    ],
    'looksmaxxing_determinism': [
        'looksmaxxing', 'looksmax', 'lookism', 'psl', 'canthal', 'jawline',
        'manlet', 'turbomanlet', 'gymcel', 'facecel', 'heightcel', 'wristcel',
        'currycel', 'ricecel', 'fakecel', 'truecel', 'volcel', 'mog', 'mogs', 'mogged'
    ],
    'fatalism_violence': [
        'rope', 'roping', 'retribution', 'cope', 'coping', 'ldar',
        'suicidefuel', 'ragefuel', 'lifefuel', 'blackpilling', 'er'
    ]
}

PHRASE_PATTERNS = [
    'its over', 'it is over', 'going er', 'go er', 'elliot rodger',
    'saint elliot', 'day of retribution', 'lie down and rot',
    'hunter eyes', 'recessed jaw', 'sexual market value'
]

ALL_SLANG_TOKENS = set()
VIOLENT_TOKENS = set(INCEL_LEXICON['fatalism_violence']) - {'cope', 'coping', 'lifefuel', 'er'}
VIOLENT_PHRASES = {'going er', 'go er', 'elliot rodger', 'saint elliot', 'day of retribution'}

for terms in INCEL_LEXICON.values():
    ALL_SLANG_TOKENS.update(terms)

URL_RE = re.compile(r'http\S+|www\.\S+|\[URL\]|\[USER\]', re.IGNORECASE)
HTML_RE = re.compile(r'<.*?>')
NON_ALPHA_RE = re.compile(r'[^a-zA-Z\s]')
SPACE_RE = re.compile(r'\s+')

def clean_text(text):
    if not isinstance(text, str):
        return ''
    text = URL_RE.sub(' ', text)
    text = HTML_RE.sub(' ', text)
    text = NON_ALPHA_RE.sub(' ', text)
    text = SPACE_RE.sub(' ', text).lower().strip()
    return text

def extract_slang(text):
    words = text.split()
    found = [w for w in words if w in ALL_SLANG_TOKENS and w != 'er']
    for phrase in PHRASE_PATTERNS:
        if phrase in text:
            found.append(phrase)
    violent_hits = sum(1 for w in words if w in VIOLENT_TOKENS) + sum(1 for p in VIOLENT_PHRASES if p in text)
    return len(found), violent_hits, found

nltk.data.path.insert(0, EXT_DIR)
sia = SentimentIntensityAnalyzer(lexicon_file='vader_lexicon.txt')

def enrich_dataframe(df, text_col='text'):
    df = df.dropna(subset=[text_col]).copy()
    df[text_col] = df[text_col].astype(str)
    df['clean_text'] = df[text_col].apply(clean_text)
    df['word_count'] = df['clean_text'].str.split().str.len()
    df = df[df['word_count'] >= 3].copy()

    slang_res = df['clean_text'].apply(extract_slang)
    df['slang_count'] = [r[0] for r in slang_res]
    df['violent_lex_hits'] = [r[1] for r in slang_res]
    df['slang_terms'] = ['|'.join(r[2]) for r in slang_res]
    df['slang_density'] = df['slang_count'] / df['word_count'].clip(lower=1)

    vader_scores = df['clean_text'].apply(sia.polarity_scores)
    df['sentiment_compound'] = [s['compound'] for s in vader_scores]
    df['sentiment_neg'] = [s['neg'] for s in vader_scores]
    df['sentiment_pos'] = [s['pos'] for s in vader_scores]
    return df

# ------------------------------------------------------------------
# 2. Carga Fuente 1: Los 8 foros de la Manosfera (Zenodo - Ribeiro et al.)
# ------------------------------------------------------------------
FORUM_MACRO_GROUP = {
    'incels': 'Incels / Blackpill',
    'red_pill_talk': 'Incels / Blackpill',
    'love_shy': 'Pre-Incel / Aislamiento',
    'mgtow': 'MGTOW',
    'avfm': 'MRA (Men Rights)',
    'pua_forum': 'PUA (Pick-Up Artists)',
    'rooshv': 'PUA / Red Pill',
    'the_attraction': 'PUA (Pick-Up Artists)'
}

print("[1/3] Cargando los 8 foros completos de Zenodo (Manosfera)...")
forum_dfs = []
for forum in sorted(FORUM_MACRO_GROUP.keys()):
    folder = os.path.join(SAMPLES_DIR, forum)
    files = glob.glob(os.path.join(folder, '*.csv'))
    loaded = 0
    for f in files:
        try:
            tmp = pd.read_csv(f, engine='python', on_bad_lines='skip', encoding='utf-8')
        except Exception:
            try:
                tmp = pd.read_csv(f, engine='python', on_bad_lines='skip', encoding='latin1')
            except Exception:
                continue
        if 'text_post' in tmp.columns:
            tmp['forum'] = forum
            tmp['macro_group'] = FORUM_MACRO_GROUP[forum]
            forum_dfs.append(tmp)
            loaded += 1
    print(f"   - {forum}: {loaded} hilos cargados")

df_mano_raw = pd.concat(forum_dfs, ignore_index=True)
keep_cols = [c for c in ['author', 'date_post', 'text_post', 'thread', 'forum', 'macro_group', 'messages_author', 'number_post', 'id_post'] if c in df_mano_raw.columns]
df_mano = df_mano_raw[keep_cols].rename(columns={'text_post': 'text'})
df_mano = enrich_dataframe(df_mano, 'text')
df_mano['source'] = 'Zenodo_Manosphere_8Forums'
print(f"   => Total Manosfera (8 foros) limpio: {len(df_mano):,} posts | {df_mano['author'].nunique():,} usuarios únicos")

# ------------------------------------------------------------------
# 3. Carga Fuente 2: EDOS (SemEval-2023 Task 10 - Etiquetas Humanas)
# ------------------------------------------------------------------
print("[2/3] Cargando EDOS (SemEval-2023 Task 10 - Reddit & Gab)...")
edos_path = os.path.join(EXT_DIR, 'edos_labelled_aggregated.csv')
df_edos = pd.read_csv(edos_path)
df_edos = enrich_dataframe(df_edos, 'text')
df_edos['source'] = 'EDOS_SemEval2023'
print(f"   => Total EDOS limpio: {len(df_edos):,} textos etiquetados por humanos")

# ------------------------------------------------------------------
# 4. Carga Fuente 3: Reddit Pill Ideologies (Hugging Face)
# ------------------------------------------------------------------
print("[3/3] Cargando Reddit Pill Ideologies (Hugging Face)...")
pills_path = os.path.join(EXT_DIR, 'reddit_pill_ideologies.csv')
df_pills_raw = pd.read_csv(pills_path)
df_pills_raw['full_text'] = (
    df_pills_raw['title'].fillna('').astype(str) + ' ' +
    df_pills_raw['text'].fillna('').astype(str)
).str.strip()

PILL_GROUP_MAP = {
    'marriedredpill': 'Red Pill (Manosphere)',
    'askMRP': 'Red Pill (Manosphere)',
    'theredpillrebooted': 'Red Pill (Manosphere)',
    'RedPillWomen': 'Red Pill (Female-oriented)',
    'RedPillWives': 'Red Pill (Female-oriented)',
    'PurplePillDebate': 'Debate (Purple Pill)',
    'ForeverAloneWomen': 'Aislamiento (Contrast)',
    'TheBluePill': 'Anti-Manosphere / Satire',
    'Feminism': 'Anti-Manosphere / Contrast'
}
df_pills_raw['ideology_group'] = df_pills_raw['subreddit'].map(PILL_GROUP_MAP).fillna('Other')
keep_p = ['subreddit', 'ideology_group', 'id', 'full_text', 'score', 'num_comments', 'upvote_ratio', 'date']
df_pills = df_pills_raw[keep_p].rename(columns={'full_text': 'text'})
df_pills = enrich_dataframe(df_pills, 'text')
df_pills['source'] = 'HF_Reddit_Pill_Ideologies'
print(f"   => Total Reddit Pill Ideologies limpio: {len(df_pills):,} posts")

# Guardar datasets limpios
mano_out = os.path.join(DATA_DIR, 'manosphere_8forums_processed.csv')
edos_out = os.path.join(DATA_DIR, 'edos_processed.csv')
pills_out = os.path.join(DATA_DIR, 'reddit_pills_processed.csv')

df_mano.to_csv(mano_out, index=False, encoding='utf-8')
df_edos.to_csv(edos_out, index=False, encoding='utf-8')
df_pills.to_csv(pills_out, index=False, encoding='utf-8')

total_records = len(df_mano) + len(df_edos) + len(df_pills)
print(f"\nTOTAL COMBINADO DEL CORPUS MULTIFUENTE: {total_records:,} registros limpios")

# Guardar resumen estadístico para el informe
summary_stats = {
    'total_records': int(total_records),
    'manosphere_8forums': {
        'rows': int(len(df_mano)),
        'unique_authors': int(df_mano['author'].nunique()),
        'forums': df_mano['forum'].value_counts().to_dict(),
        'authors_ge_5_posts': int((df_mano['author'].value_counts() >= 5).sum()),
        'authors_ge_10_posts': int((df_mano['author'].value_counts() >= 10).sum()),
        'mean_word_count': round(float(df_mano['word_count'].mean()), 2),
        'mean_sentiment_compound': round(float(df_mano['sentiment_compound'].mean()), 4),
        'pct_with_slang': round(float((df_mano['slang_count'] > 0).mean() * 100), 2)
    },
    'edos_semeval2023': {
        'rows': int(len(df_edos)),
        'label_sexist': df_edos['label_sexist'].value_counts().to_dict(),
        'label_category': df_edos['label_category'].value_counts().to_dict(),
        'splits': df_edos['split'].value_counts().to_dict()
    },
    'reddit_pills': {
        'rows': int(len(df_pills)),
        'subreddits': df_pills['subreddit'].value_counts().to_dict(),
        'ideology_groups': df_pills['ideology_group'].value_counts().to_dict()
    }
}

# ------------------------------------------------------------------
# 5. Visualizaciones de Alta Calidad (300 DPI) para el Trabajo Final
# ------------------------------------------------------------------
sns.set_theme(style='whitegrid', font_scale=1.05)

# FIG 1: Volumen consolidado por fuente y comunidad
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
source_counts = pd.Series({
    'EDOS SemEval-2023\n(Reddit & Gab - Etiquetado)': len(df_edos),
    'Zenodo Manosphere\n(8 Foros Longitudinales)': len(df_mano),
    'Reddit Pill Ideologies\n(9 Subreddits Contraste)': len(df_pills)
})
sns.barplot(x=source_counts.values, y=source_counts.index, hue=source_counts.index, palette=['#1d4ed8', '#b91c1c', '#0f766e'], legend=False, ax=axes[0])
axes[0].set_title(f'Corpus Multifuerte Consolidado (Total: {total_records:,} textos)', fontweight='bold')
axes[0].set_xlabel('Número de Publicaciones Válidas')
for i, v in enumerate(source_counts.values):
    axes[0].text(v + 300, i, f'{v:,}', va='center', fontweight='bold')
axes[0].set_xlim(0, max(source_counts.values) * 1.2)

forum_counts = df_mano['forum'].value_counts()
sns.barplot(x=forum_counts.values, y=forum_counts.index, hue=forum_counts.index, palette='rocket', legend=False, ax=axes[1])
axes[1].set_title('Desglose de los 8 Foros de la Manosfera (Zenodo)', fontweight='bold')
axes[1].set_xlabel('Número de Publicaciones')
for i, v in enumerate(forum_counts.values):
    axes[1].text(v + 35, i, f'{v:,}', va='center', fontsize=9)
axes[1].set_xlim(0, max(forum_counts.values) * 1.18)

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_01_corpus_overview.png'), dpi=300)
plt.close()

# FIG 2: Distribución de etiquetas humanas en EDOS (Binaria y Categorías de Severidad)
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sex_counts = df_edos['label_sexist'].value_counts()
sns.barplot(x=sex_counts.index, y=sex_counts.values, hue=sex_counts.index, palette=['#475569', '#dc2626'], legend=False, ax=axes[0])
axes[0].set_title('EDOS Subtarea A: Clasificación Binaria (Ground Truth)', fontweight='bold')
axes[0].set_ylabel('Publicaciones')
for i, v in enumerate(sex_counts.values):
    pct = v / len(df_edos) * 100
    axes[0].text(i, v + 250, f'{v:,} ({pct:.1f}%)', ha='center', fontweight='bold')
axes[0].set_ylim(0, max(sex_counts.values) * 1.15)

cat_df = df_edos[df_edos['label_category'] != 'none']['label_category'].value_counts()
short_labels = {
    '2. derogation': 'Derogación / Deshumanización',
    '3. animosity': 'Animosidad / Hostilidad',
    '4. prejudiced discussions': 'Discusión Prejuiciosa',
    '1. threats, plans to harm and incitement': 'Amenazas e Incitación al Daño'
}
cat_df.index = [short_labels.get(x, x) for x in cat_df.index]
sns.barplot(x=cat_df.values, y=cat_df.index, hue=cat_df.index, palette=['#ef4444', '#f97316', '#eab308', '#7f1d1d'], legend=False, ax=axes[1])
axes[1].set_title('EDOS Subtarea B: Categorías de Sexismo y Amenazas', fontweight='bold')
axes[1].set_xlabel('Publicaciones Etiquetadas por Expertos')
for i, v in enumerate(cat_df.values):
    axes[1].text(v + 35, i, f'{v:,}', va='center', fontweight='bold')
axes[1].set_xlim(0, max(cat_df.values) * 1.18)

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_02_edos_categories.png'), dpi=300)
plt.close()

# FIG 3: Comparativa de Densidad de Criptolecto vs Negatividad entre los 8 Foros
forum_profile = df_mano.groupby('forum').agg(
    slang_pct=('slang_count', lambda s: (s > 0).mean() * 100),
    neg_mean=('sentiment_neg', 'mean'),
    posts=('clean_text', 'count')
).reset_index().sort_values('slang_pct', ascending=False)

fig, ax = plt.subplots(figsize=(10, 5.5))
scatter = ax.scatter(
    forum_profile['slang_pct'], forum_profile['neg_mean'],
    s=forum_profile['posts'] / 4, alpha=0.8,
    c=forum_profile['slang_pct'], cmap='YlOrRd', edgecolors='black', linewidth=1.2
)
for _, row in forum_profile.iterrows():
    ax.annotate(
        f"{row['forum']} ({row['slang_pct']:.1f}%)",
        (row['slang_pct'], row['neg_mean']),
        textcoords="offset points", xytext=(8, 4), fontsize=10, fontweight='bold'
    )
ax.set_title('Mapa de Radicalización en la Manosfera: Uso de Criptolecto vs. Negatividad', fontweight='bold')
ax.set_xlabel('% de Publicaciones con Jerga / Neologismos Especializados')
ax.set_ylabel('Intensidad de Sentimiento Negativo Promedio (VADER)')
ax.set_xlim(0, forum_profile['slang_pct'].max() * 1.25)
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_03_manosphere_radicalization_map.png'), dpi=300)
plt.close()

# FIG 4: Top 20 Neologismos en el Corpus Ampliado (Manosfera 8 foros)
all_terms = []
for s in df_mano['slang_terms']:
    if isinstance(s, str) and s:
        all_terms.extend(s.split('|'))
top20 = pd.Series(all_terms).value_counts().head(20)
summary_stats['top_15_neologisms'] = top20.head(15).to_dict()

plt.figure(figsize=(10, 6))
sns.barplot(x=top20.values, y=top20.index, hue=top20.index, palette='viridis', legend=False)
plt.title('Top 20 Neologismos y Jerga de la Manosfera (8 Foros Consolidados)', fontweight='bold')
plt.xlabel('Frecuencia Absoluta en el Corpus')
plt.ylabel('Término / Criptolecto')
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_04_top20_neologisms.png'), dpi=300)
plt.close()

# FIG 5: Trayectoria Longitudinal de "Spiraling" en los 8 Foros (Usuarios >= 10 posts)
ac = df_mano['author'].value_counts()
prolific = ac[ac >= 10].index
df_long = df_mano[df_mano['author'].isin(prolific)].copy()
df_long['post_seq'] = df_long.groupby('author').cumcount() + 1
df_long_w = df_long[df_long['post_seq'] <= 20]
traj = df_long_w.groupby('post_seq').agg(
    neg=('sentiment_neg', 'mean'),
    slang=('slang_count', 'mean')
).reset_index()

fig, ax1 = plt.subplots(figsize=(10.5, 5))
ax1.plot(traj['post_seq'], traj['neg'], color='#b91c1c', marker='o', linewidth=2.5, label='Sentimiento Negativo Promedio')
ax1.set_xlabel('Secuencia Cronológica de Publicaciones del Usuario (Posts 1 al 20)')
ax1.set_ylabel('Sentimiento Negativo (VADER)', color='#b91c1c', fontweight='bold')
ax1.tick_params(axis='y', labelcolor='#b91c1c')

ax2 = ax1.twinx()
ax2.plot(traj['post_seq'], traj['slang'], color='#1d4ed8', marker='s', linestyle='--', linewidth=2.5, label='Densidad de Neologismos')
ax2.set_ylabel('Neologismos Promedio por Publicación', color='#1d4ed8', fontweight='bold')
ax2.tick_params(axis='y', labelcolor='#1d4ed8')

plt.title(f'Trayectoria Longitudinal de "Spiraling" en 8 Foros (n = {len(prolific)} usuarios activos)', fontweight='bold')
fig.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_05_spiraling_8forums.png'), dpi=300)
plt.close()

with open(os.path.join(FIG_DIR, 'eda_summary_stats.json'), 'w', encoding='utf-8') as f:
    json.dump(summary_stats, f, indent=2, ensure_ascii=False)

print("EDA ampliado y 5 visualizaciones generadas exitosamente en:", FIG_DIR)

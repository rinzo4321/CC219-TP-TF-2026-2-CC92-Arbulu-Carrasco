import os
import json
import joblib
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import StandardScaler
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    classification_report, roc_curve
)

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
FIG_DIR = os.path.join(BASE_DIR, 'figures', 'tf')
MODEL_DIR = os.path.join(BASE_DIR, 'models')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

sns.set_theme(style='whitegrid', font_scale=1.02)

print("Cargando datasets procesados...")
df_edos = pd.read_csv(os.path.join(DATA_DIR, 'edos_processed.csv'))
df_mano = pd.read_csv(os.path.join(DATA_DIR, 'manosphere_8forums_processed.csv'))
df_pills = pd.read_csv(os.path.join(DATA_DIR, 'reddit_pills_processed.csv'))

all_metrics = {}

# ======================================================================
# PREGUNTA 1: CLASIFICACIÓN DE MISOGINIA, ODIO Y AMENAZAS (EDOS 20k)
# ======================================================================
print("\n=== PREGUNTA 1: Clasificación de Misoginia y Amenazas (EDOS) ===")

train_edos = df_edos[df_edos['split'].isin(['train', 'dev'])].copy()
test_edos = df_edos[df_edos['split'] == 'test'].copy()

X_train_q1 = train_edos['clean_text'].fillna('').astype(str)
y_train_q1 = (train_edos['label_sexist'] == 'sexist').astype(int)
X_test_q1 = test_edos['clean_text'].fillna('').astype(str)
y_test_q1 = (test_edos['label_sexist'] == 'sexist').astype(int)

print(f"EDOS Train/Dev: {len(X_train_q1):,} | Test Oficial: {len(X_test_q1):,}")

# Vectorizador combinado: palabras (1,2) + subpalabras/caracteres (3,5) para capturar neologismos
word_vec = TfidfVectorizer(max_features=12000, ngram_range=(1, 2), sublinear_tf=True, min_df=2)
char_vec = TfidfVectorizer(max_features=12000, analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True, min_df=3)
union_vec = FeatureUnion([('word', word_vec), ('char', char_vec)])

X_tr_vec = union_vec.fit_transform(X_train_q1)
X_te_vec = union_vec.transform(X_test_q1)

# Embeddings densos SVD (150 dim) + features léxicos para MLP
svd = TruncatedSVD(n_components=150, random_state=42)
X_tr_svd = svd.fit_transform(X_tr_vec)
X_te_svd = svd.transform(X_te_vec)

lex_cols = ['word_count', 'slang_count', 'slang_density', 'sentiment_compound', 'sentiment_neg', 'sentiment_pos']
scaler_q1 = StandardScaler()
X_tr_lex = scaler_q1.fit_transform(train_edos[lex_cols].fillna(0))
X_te_lex = scaler_q1.transform(test_edos[lex_cols].fillna(0))

X_tr_dense = np.hstack([X_tr_svd, X_tr_lex])
X_te_dense = np.hstack([X_te_svd, X_te_lex])

q1_models = {
    'Multinomial Naive Bayes': (MultinomialNB(alpha=0.5), 'sparse'),
    'Logistic Regression (Balanced)': (LogisticRegression(max_iter=1000, C=1.5, class_weight='balanced', random_state=42), 'sparse'),
    'Linear SVM (Calibrated)': (CalibratedClassifierCV(LinearSVC(C=0.5, class_weight='balanced', random_state=42), cv=3), 'sparse'),
    'Random Forest (Balanced)': (RandomForestClassifier(n_estimators=150, max_depth=35, class_weight='balanced', n_jobs=-1, random_state=42), 'sparse'),
    'MLP Neural Net (SVD+VADER)': (MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=30, early_stopping=True, random_state=42), 'dense')
}

q1_results = {}
roc_curves_data = {}
best_q1_name = None
best_q1_f1 = -1
best_q1_model = None
best_q1_preds = None

for name, (model, mode) in q1_models.items():
    Xtr = X_tr_vec if mode == 'sparse' else X_tr_dense
    Xte = X_te_vec if mode == 'sparse' else X_te_dense
    model.fit(Xtr, y_train_q1)
    y_pred = model.predict(Xte)
    y_prob = model.predict_proba(Xte)[:, 1]

    acc = accuracy_score(y_test_q1, y_pred)
    prec = precision_score(y_test_q1, y_pred, zero_division=0)
    rec = recall_score(y_test_q1, y_pred, zero_division=0)
    f1_pos = f1_score(y_test_q1, y_pred, zero_division=0)
    f1_mac = f1_score(y_test_q1, y_pred, average='macro')
    f1_wgt = f1_score(y_test_q1, y_pred, average='weighted')
    roc = roc_auc_score(y_test_q1, y_prob)
    pr_auc = average_precision_score(y_test_q1, y_prob)

    q1_results[name] = {
        'Accuracy': round(float(acc), 4),
        'Precision_Sexist': round(float(prec), 4),
        'Recall_Sexist': round(float(rec), 4),
        'F1_Sexist': round(float(f1_pos), 4),
        'F1_Macro': round(float(f1_mac), 4),
        'F1_Weighted': round(float(f1_wgt), 4),
        'ROC_AUC': round(float(roc), 4),
        'PR_AUC': round(float(pr_auc), 4)
    }
    fpr, tpr, _ = roc_curve(y_test_q1, y_prob)
    roc_curves_data[name] = (fpr, tpr, roc)
    print(f"  [{name}] Acc={acc:.4f} | F1-Macro={f1_mac:.4f} | ROC-AUC={roc:.4f} | PR-AUC={pr_auc:.4f}")

    if f1_mac > best_q1_f1:
        best_q1_f1 = f1_mac
        best_q1_name = name
        best_q1_model = model
        best_q1_preds = y_pred

# Subtarea 1B: Clasificación Multiclase (5 categorías incluyendo Threats & Incitement)
print("\n--- Subtarea 1B: Clasificación Multiclase EDOS (5 categorías) ---")
y_tr_multi = train_edos['label_category']
y_te_multi = test_edos['label_category']

multi_lr = LogisticRegression(max_iter=1000, C=1.2, class_weight='balanced', random_state=42)
multi_lr.fit(X_tr_vec, y_tr_multi)
y_pred_multi = multi_lr.predict(X_te_vec)
q1b_acc = accuracy_score(y_te_multi, y_pred_multi)
q1b_f1m = f1_score(y_te_multi, y_pred_multi, average='macro')
q1b_f1w = f1_score(y_te_multi, y_pred_multi, average='weighted')
q1b_report = classification_report(y_te_multi, y_pred_multi, output_dict=True)
print(f"  [Multiclase 5-cat LR Balanced] Acc={q1b_acc:.4f} | F1-Macro={q1b_f1m:.4f} | F1-Weighted={q1b_f1w:.4f}")

# Entrenar modelo interpretable dedicado (Word TF-IDF + LR Balanced) para XAI y GUI
word_pipe = Pipeline([
    ('tfidf', TfidfVectorizer(max_features=12000, ngram_range=(1, 2), sublinear_tf=True, min_df=2, stop_words='english')),
    ('clf', LogisticRegression(max_iter=1000, C=1.5, class_weight='balanced', random_state=42))
])
word_pipe.fit(X_train_q1, y_train_q1)

# Guardar modelo principal y pipeline interpretable para GUI
joblib.dump({'vectorizer': union_vec, 'model': best_q1_model, 'multi_model': multi_lr, 'word_pipe': word_pipe}, os.path.join(MODEL_DIR, 'edos_risk_models.joblib'))

# FIG 6: Comparación de modelos Q1 y Curvas ROC
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
res_df = pd.DataFrame(q1_results).T.sort_values('F1_Macro', ascending=True)
y_pos = np.arange(len(res_df))
axes[0].barh(y_pos - 0.18, res_df['F1_Macro'], height=0.35, color='#b91c1c', label='F1-Macro')
axes[0].barh(y_pos + 0.18, res_df['ROC_AUC'], height=0.35, color='#1d4ed8', label='ROC-AUC')
axes[0].set_yticks(y_pos)
axes[0].set_yticklabels(res_df.index, fontsize=9.5)
axes[0].set_xlim(0.5, 1.0)
axes[0].set_xlabel('Puntaje')
axes[0].set_title('Pregunta 1: Comparativa de Modelos en Test Oficial EDOS', fontweight='bold')
axes[0].legend(loc='lower right')
for i, (f1v, rocv) in enumerate(zip(res_df['F1_Macro'], res_df['ROC_AUC'])):
    axes[0].text(f1v + 0.008, i - 0.18, f'{f1v:.3f}', va='center', fontsize=8.5, fontweight='bold')
    axes[0].text(rocv + 0.008, i + 0.18, f'{rocv:.3f}', va='center', fontsize=8.5, fontweight='bold')

for name, (fpr, tpr, auc_v) in roc_curves_data.items():
    axes[1].plot(fpr, tpr, linewidth=2, label=f'{name} (AUC={auc_v:.3f})')
axes[1].plot([0, 1], [0, 1], 'k--', alpha=0.5)
axes[1].set_title('Curvas ROC - Detección de Misoginia y Discurso de Odio', fontweight='bold')
axes[1].set_xlabel('Tasa de Falsos Positivos (FPR)')
axes[1].set_ylabel('Tasa de Verdaderos Positivos (TPR)')
axes[1].legend(fontsize=8.5, loc='lower right')

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_06_q1_model_comparison_roc.png'), dpi=300)
plt.close()

# FIG 7: Matriz de Confusión + Explainable AI (Top términos discriminativos)
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
cm = confusion_matrix(y_test_q1, best_q1_preds)
sns.heatmap(cm, annot=True, fmt='d', cmap='Reds', cbar=False,
            xticklabels=['No Sexista', 'Sexista / Odio'],
            yticklabels=['No Sexista', 'Sexista / Odio'], ax=axes[0], annot_kws={'size': 12, 'weight': 'bold'})
axes[0].set_title(f'Matriz de Confusión: {best_q1_name}', fontweight='bold')
axes[0].set_xlabel('Predicción')
axes[0].set_ylabel('Etiqueta Real (Expertos Humanos)')

feat_names = word_pipe.named_steps['tfidf'].get_feature_names_out()
coefs = word_pipe.named_steps['clf'].coef_[0]
top_pos_idx = np.argsort(coefs)[-12:]
top_neg_idx = np.argsort(coefs)[:8]
sel_idx = np.concatenate([top_neg_idx, top_pos_idx])
sel_terms = feat_names[sel_idx]
sel_vals = coefs[sel_idx]
colors_xai = ['#1d4ed8' if v < 0 else '#b91c1c' for v in sel_vals]

axes[1].barh(sel_terms, sel_vals, color=colors_xai)
axes[1].axvline(0, color='black', linewidth=0.8)
axes[1].set_title('Explainable AI: Pesos de Términos (Misoginia vs. Neutral)', fontweight='bold')
axes[1].set_xlabel('Coeficiente del Modelo (Log-Odds)')

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_07_q1_confusion_xai.png'), dpi=300)
plt.close()

# ======================================================================
# TRANSFERENCIA CROSS-DOMAIN (EDOS -> 8 Foros Manosfera + Reddit Pills)
# ======================================================================
print("\n--- Transferencia Cross-Domain: Aplicando clasificador EDOS a Manosfera y Reddit ---")
X_mano_vec = union_vec.transform(df_mano['clean_text'].fillna('').astype(str))
df_mano['edos_sexist_prob'] = best_q1_model.predict_proba(X_mano_vec)[:, 1]
df_mano['edos_pred_cat'] = multi_lr.predict(X_mano_vec)

X_pills_vec = union_vec.transform(df_pills['clean_text'].fillna('').astype(str))
df_pills['edos_sexist_prob'] = best_q1_model.predict_proba(X_pills_vec)[:, 1]

# Guardar manosfera enriquecida con scores EDOS
df_mano.to_csv(os.path.join(DATA_DIR, 'manosphere_8forums_processed.csv'), index=False, encoding='utf-8')

mano_risk = df_mano.groupby('forum').agg(
    sexist_rate=('edos_sexist_prob', lambda s: (s >= 0.5).mean() * 100),
    threat_rate=('edos_pred_cat', lambda s: (s == '1. threats, plans to harm and incitement').mean() * 100),
    mean_prob=('edos_sexist_prob', 'mean')
).reset_index()
mano_risk['platform'] = 'Zenodo Forum'

pills_risk = df_pills.groupby('subreddit').agg(
    sexist_rate=('edos_sexist_prob', lambda s: (s >= 0.5).mean() * 100),
    mean_prob=('edos_sexist_prob', 'mean')
).reset_index().rename(columns={'subreddit': 'forum'})
pills_risk['platform'] = 'Reddit Subreddit'

combined_risk = pd.concat([mano_risk[['forum', 'sexist_rate', 'platform']], pills_risk[['forum', 'sexist_rate', 'platform']]], ignore_index=True)
combined_risk = combined_risk.sort_values('sexist_rate', ascending=False)

plt.figure(figsize=(11, 6))
sns.barplot(data=combined_risk, x='sexist_rate', y='forum', hue='platform', palette={'Zenodo Forum': '#b91c1c', 'Reddit Subreddit': '#0f766e'})
plt.title('Transferencia Cross-Domain: Prevalencia Predicha de Misoginia/Riesgo por Comunidad', fontweight='bold')
plt.xlabel('% de Publicaciones Clasificadas como Misóginas / Alto Riesgo (Modelo EDOS)')
plt.ylabel('Foro / Subreddit')
plt.legend(title='Plataforma')
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_08_crossdomain_transfer_risk.png'), dpi=300)
plt.close()

# ======================================================================
# PREGUNTA 2: PREDICCIÓN LONGITUDINAL DE ESCALAMIENTO ("SPIRALING")
# ======================================================================
print("\n=== PREGUNTA 2: Predicción Longitudinal de Escalamiento por Usuario ===")

# Construir dataset a nivel de usuario (usuarios con >= 6 posts en los 8 foros)
author_counts = df_mano['author'].value_counts()
valid_authors = author_counts[author_counts >= 6].index

user_rows = []
for author, grp in df_mano[df_mano['author'].isin(valid_authors)].groupby('author'):
    grp = grp.reset_index(drop=True)
    n = len(grp)
    mid = n // 2
    early = grp.iloc[:mid]
    late = grp.iloc[mid:]

    # Calcular pendientes (slopes) en la ventana temprana
    x_idx = np.arange(len(early))
    neg_slope = np.polyfit(x_idx, early['sentiment_neg'].values, 1)[0] if len(early) > 1 else 0.0
    slang_slope = np.polyfit(x_idx, early['slang_count'].values, 1)[0] if len(early) > 1 else 0.0
    prob_slope = np.polyfit(x_idx, early['edos_sexist_prob'].values, 1)[0] if len(early) > 1 else 0.0

    # Target: el usuario escala a riesgo alto en su ventana tardía si supera el umbral de probabilidad hostil o presenta marcadores violentos
    late_high_risk = int(
        (late['edos_sexist_prob'].max() >= 0.72) or
        (late['violent_lex_hits'].sum() >= 1) or
        ((late['sentiment_neg'].mean() > early['sentiment_neg'].mean() + 0.04) and (late['slang_count'].mean() >= 0.5))
    )

    user_rows.append({
        'author': author,
        'total_posts': n,
        'early_posts': len(early),
        'early_neg_mean': early['sentiment_neg'].mean(),
        'early_neg_max': early['sentiment_neg'].max(),
        'early_neg_slope': neg_slope,
        'early_slang_mean': early['slang_count'].mean(),
        'early_slang_max': early['slang_count'].max(),
        'early_slang_slope': slang_slope,
        'early_edos_prob_mean': early['edos_sexist_prob'].mean(),
        'early_edos_prob_max': early['edos_sexist_prob'].max(),
        'early_edos_prob_slope': prob_slope,
        'early_word_count_mean': early['word_count'].mean(),
        'is_incel_forum': int(early['forum'].isin(['incels', 'red_pill_talk']).mean() >= 0.5),
        'escalates': late_high_risk
    })

df_users = pd.DataFrame(user_rows)
df_users.to_csv(os.path.join(DATA_DIR, 'user_spiraling_features.csv'), index=False)
print(f"Usuarios con trayectoria >= 6 posts: {len(df_users)} | Tasa de escalamiento: {df_users['escalates'].mean()*100:.1f}%")

q2_feats = [
    'early_posts', 'early_neg_mean', 'early_neg_max', 'early_neg_slope',
    'early_slang_mean', 'early_slang_max', 'early_slang_slope',
    'early_edos_prob_mean', 'early_edos_prob_max', 'early_edos_prob_slope',
    'early_word_count_mean', 'is_incel_forum'
]
X_q2 = df_users[q2_feats].fillna(0)
y_q2 = df_users['escalates']

X_q2_tr, X_q2_te, y_q2_tr, y_q2_te = train_test_split(X_q2, y_q2, test_size=0.25, stratify=y_q2, random_state=42)

q2_models = {
    'Logistic Regression': Pipeline([('sc', StandardScaler()), ('clf', LogisticRegression(class_weight='balanced', random_state=42))]),
    'Random Forest': RandomForestClassifier(n_estimators=200, max_depth=8, class_weight='balanced', random_state=42),
    'HistGradientBoosting': HistGradientBoostingClassifier(max_depth=5, learning_rate=0.05, max_iter=150, random_state=42),
    'MLP Neural Network': Pipeline([('sc', StandardScaler()), ('clf', MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=300, random_state=42))])
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
q2_results = {}
rf_q2_fitted = None

for name, model in q2_models.items():
    cv_scores = cross_validate(model, X_q2, y_q2, cv=cv, scoring=['accuracy', 'f1_macro', 'roc_auc'])
    model.fit(X_q2_tr, y_q2_tr)
    y_p = model.predict(X_q2_te)
    y_pr = model.predict_proba(X_q2_te)[:, 1]
    if name == 'Random Forest':
        rf_q2_fitted = model

    q2_results[name] = {
        'CV_Accuracy': round(float(cv_scores['test_accuracy'].mean()), 4),
        'CV_F1_Macro': round(float(cv_scores['test_f1_macro'].mean()), 4),
        'CV_ROC_AUC': round(float(cv_scores['test_roc_auc'].mean()), 4),
        'Test_Accuracy': round(float(accuracy_score(y_q2_te, y_p)), 4),
        'Test_F1_Macro': round(float(f1_score(y_q2_te, y_p, average='macro')), 4),
        'Test_ROC_AUC': round(float(roc_auc_score(y_q2_te, y_pr)), 4)
    }
    print(f"  [{name}] CV-AUC={cv_scores['test_roc_auc'].mean():.4f} | Test-Acc={accuracy_score(y_q2_te, y_p):.4f} | Test-AUC={roc_auc_score(y_q2_te, y_pr):.4f}")

# FIG 9: Predicción Longitudinal Q2 + Feature Importance (Explainable AI)
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
q2_df = pd.DataFrame(q2_results).T.sort_values('CV_ROC_AUC', ascending=True)
y_p2 = np.arange(len(q2_df))
axes[0].barh(y_p2 - 0.17, q2_df['CV_F1_Macro'], height=0.33, color='#0f766e', label='5-Fold CV F1-Macro')
axes[0].barh(y_p2 + 0.17, q2_df['CV_ROC_AUC'], height=0.33, color='#b91c1c', label='5-Fold CV ROC-AUC')
axes[0].set_yticks(y_p2)
axes[0].set_yticklabels(q2_df.index)
axes[0].set_xlim(0.4, 1.0)
axes[0].set_title('Pregunta 2: Predicción de "Spiraling" (5-Fold CV)', fontweight='bold')
axes[0].legend(loc='lower right')
for i, (f1v, aucv) in enumerate(zip(q2_df['CV_F1_Macro'], q2_df['CV_ROC_AUC'])):
    axes[0].text(f1v + 0.008, i - 0.17, f'{f1v:.3f}', va='center', fontsize=8.5, fontweight='bold')
    axes[0].text(aucv + 0.008, i + 0.17, f'{aucv:.3f}', va='center', fontsize=8.5, fontweight='bold')

importances = pd.Series(rf_q2_fitted.feature_importances_, index=q2_feats).sort_values(ascending=True)
sns.barplot(x=importances.values, y=importances.index, hue=importances.index, palette='magma', legend=False, ax=axes[1])
axes[1].set_title('Importancia de Variables Tempranas para Predecir Escalamiento', fontweight='bold')
axes[1].set_xlabel('Importancia (Gini / Random Forest)')

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_09_q2_spiraling_prediction.png'), dpi=300)
plt.close()

# ======================================================================
# PREGUNTA 3: CLASIFICACIÓN IDEOLÓGICA Y EXTRACCIÓN DE CRIPTOLECTO
# ======================================================================
print("\n=== PREGUNTA 3: Clasificación Ideológica y Criptolecto Emergente ===")

df_q3_incel = df_mano[df_mano['forum'].isin(['incels', 'red_pill_talk', 'love_shy'])][['clean_text']].copy()
df_q3_incel['ideology_class'] = 'Incels / Blackpill'

df_q3_rp = pd.concat([
    df_mano[df_mano['forum'].isin(['mgtow', 'pua_forum', 'rooshv', 'the_attraction', 'avfm'])][['clean_text']],
    df_pills[df_pills['subreddit'].isin(['marriedredpill', 'askMRP', 'theredpillrebooted'])][['clean_text']]
], ignore_index=True)
df_q3_rp['ideology_class'] = 'Red Pill / MGTOW / PUA'

df_q3_contrast = df_pills[df_pills['subreddit'].isin(['TheBluePill', 'Feminism', 'ForeverAloneWomen'])][['clean_text']].copy()
df_q3_contrast['ideology_class'] = 'Contraste / Anti-Manosphere'

df_q3 = pd.concat([df_q3_incel, df_q3_rp, df_q3_contrast], ignore_index=True).dropna()
# Remover artefactos boilerplate de motores de foros (XenForo/vBulletin) para evitar leakage
import re as _re
_boilerplate = _re.compile(r'\b(click\s+to\s+expand|click\s+expand|expand|originally\s+posted|last\s+edited|edited|quote|said|wrote|click)\b', _re.IGNORECASE)
df_q3['clean_text'] = df_q3['clean_text'].astype(str).apply(lambda s: _re.sub(r'\s+', ' ', _boilerplate.sub(' ', s)).strip())
print("Distribución Q3:", df_q3['ideology_class'].value_counts().to_dict())

X_q3_tr, X_q3_te, y_q3_tr, y_q3_te = train_test_split(
    df_q3['clean_text'], df_q3['ideology_class'], test_size=0.25, stratify=df_q3['ideology_class'], random_state=42
)

vec_q3 = TfidfVectorizer(max_features=12000, ngram_range=(1, 2), sublinear_tf=True, min_df=3, stop_words='english')
X_q3_tr_v = vec_q3.fit_transform(X_q3_tr)
X_q3_te_v = vec_q3.transform(X_q3_te)

q3_models = {
    'Multinomial Naive Bayes': MultinomialNB(alpha=0.5),
    'Logistic Regression (Balanced)': LogisticRegression(max_iter=1000, C=1.5, class_weight='balanced', random_state=42),
    'Linear SVM (Balanced)': LinearSVC(C=0.7, class_weight='balanced', random_state=42),
    'Random Forest (Balanced)': RandomForestClassifier(n_estimators=150, max_depth=35, class_weight='balanced', n_jobs=-1, random_state=42)
}

q3_results = {}
best_q3_preds = None
lr_q3_model = None
for name, model in q3_models.items():
    model.fit(X_q3_tr_v, y_q3_tr)
    yp = model.predict(X_q3_te_v)
    acc = accuracy_score(y_q3_te, yp)
    f1m = f1_score(y_q3_te, yp, average='macro')
    f1w = f1_score(y_q3_te, yp, average='weighted')
    q3_results[name] = {
        'Accuracy': round(float(acc), 4),
        'F1_Macro': round(float(f1m), 4),
        'F1_Weighted': round(float(f1w), 4)
    }
    print(f"  [{name}] Acc={acc:.4f} | F1-Macro={f1m:.4f} | F1-Weighted={f1w:.4f}")
    if name == 'Logistic Regression (Balanced)':
        lr_q3_model = model
        best_q3_preds = yp

# Guardar modelo Q3 para GUI
joblib.dump({'vectorizer': vec_q3, 'model': lr_q3_model}, os.path.join(MODEL_DIR, 'ideology_classifier.joblib'))

# FIG 10: Matriz de Confusión Q3 + Extracción Automática de Criptolecto Incel (XAI)
fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.5))
classes_q3 = lr_q3_model.classes_
cm3 = confusion_matrix(y_q3_te, best_q3_preds, labels=classes_q3)
sns.heatmap(cm3, annot=True, fmt='d', cmap='Blues', cbar=False,
            xticklabels=['Contraste', 'Incels/Blackpill', 'RedPill/MGTOW'],
            yticklabels=['Contraste', 'Incels/Blackpill', 'RedPill/MGTOW'], ax=axes[0], annot_kws={'size': 11, 'weight': 'bold'})
axes[0].set_title('Pregunta 3: Matriz de Confusión Ideológica (LR Balanced)', fontweight='bold')
axes[0].set_xlabel('Clase Predicha')
axes[0].set_ylabel('Clase Real')

# Top 15 términos más distintivos de "Incels / Blackpill" extraídos automáticamente por el modelo
incel_idx = list(classes_q3).index('Incels / Blackpill')
q3_feats = vec_q3.get_feature_names_out()
top_incel_idx = np.argsort(lr_q3_model.coef_[incel_idx])[-15:]
top_incel_terms = q3_feats[top_incel_idx]
top_incel_weights = lr_q3_model.coef_[incel_idx][top_incel_idx]

sns.barplot(x=top_incel_weights, y=top_incel_terms, hue=top_incel_terms, palette='Reds_d', legend=False, ax=axes[1])
axes[1].set_title('Extracción Automática de Criptolecto Incel/Blackpill (XAI)', fontweight='bold')
axes[1].set_xlabel('Peso Discriminativo en el Clasificador')

plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'tf_10_q3_ideology_cryptolect_xai.png'), dpi=300)
plt.close()

# Guardar todas las métricas en JSON para el informe
all_metrics = {
    'Q1_EDOS_Binary': q1_results,
    'Q1_Best_Model': best_q1_name,
    'Q1B_EDOS_Multiclass_5Cat': {
        'Accuracy': round(float(q1b_acc), 4),
        'F1_Macro': round(float(q1b_f1m), 4),
        'F1_Weighted': round(float(q1b_f1w), 4),
        'Threats_Recall': round(float(q1b_report['1. threats, plans to harm and incitement']['recall']), 4),
        'Threats_F1': round(float(q1b_report['1. threats, plans to harm and incitement']['f1-score']), 4)
    },
    'CrossDomain_Risk_By_Forum': combined_risk.to_dict(orient='records'),
    'Q2_Spiraling_Users_Count': int(len(df_users)),
    'Q2_Escalation_Rate': round(float(df_users['escalates'].mean()), 4),
    'Q2_Spiraling_Models': q2_results,
    'Q2_Top_Feature_Importances': {k: round(float(v), 4) for k, v in importances.sort_values(ascending=False).head(6).items()},
    'Q3_Ideology_Models': q3_results,
    'Q3_Top_Extracted_Incel_Terms': list(reversed(top_incel_terms.tolist()))
}

with open(os.path.join(FIG_DIR, 'tf_modeling_results.json'), 'w', encoding='utf-8') as f:
    json.dump(all_metrics, f, indent=2, ensure_ascii=False)

print("\nTodos los experimentos de Modelización (Q1, Q2 y Q3) finalizados con éxito.")

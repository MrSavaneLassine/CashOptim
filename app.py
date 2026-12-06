import streamlit as st

# =====================================================
# CONFIGURATION DE LA PAGE
# =====================================================
st.set_page_config(
    page_title="CashOptim",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =======================
# INJECTION DU STYLE CSS
# =======================
# Palette alignée sur la maquette CashOptim (thème sombre navy + accent teal)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=DM+Serif+Display:ital@0;1&display=swap');

:root {
    --navy-deep:  #0F1923;   /* sidebar */
    --navy-bg:    #101923;   /* fond principal */
    --panel:      #152233;   /* cartes */
    --panel-alt:  #18243A;   /* cartes secondaires */
    --border:     #23324580;
    --teal:       #2DD4BF;
    --teal-dim:   #0F3B33;
    --ice:        #CADCFC;
    --white:      #F4F7FC;
    --slate:      #7C8BA6;
    --slate-dim:  #4B5A73;
    --positive:   #34D399;
    --negative:   #F87171;
}

/* ── Reset & Base ── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif !important;
    background-color: var(--navy-bg) !important;
    color: var(--white) !important;
}

/* ── Masquer éléments Streamlit ── */
#MainMenu, footer, header, [data-testid="stHeader"] { visibility: hidden !important; height: 0px !important; }
.block-container {
    padding-top: 2.2rem !important;
    padding-bottom: 2rem !important;
    padding-left: 3rem !important;
    padding-right: 3rem !important;
    max-width: 1400px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: var(--navy-deep) !important;
    border-right: 1px solid #1E2A3C !important;
    width: 280px !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--slate) !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Logo zone ── */
.sidebar-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 0px 20px 0px;
    border-bottom: 1px solid #1E2A3C;
    margin-bottom: 18px;
}
.sidebar-logo-mark {
    width: 32px; height: 32px; border-radius: 8px; flex-shrink: 0;
    background: linear-gradient(135deg, var(--teal), #1A8F82);
    display: flex; align-items: center; justify-content: center;
    font-family: 'DM Serif Display', serif;
    color: #04120F; font-size: 17px; font-weight: 700;
}
.sidebar-logo-title {
    font-family: 'DM Serif Display', serif !important;
    font-size: 22px !important;
    font-weight: 400 !important;
    color: #FFFFFF !important;
    letter-spacing: -0.3px;
    line-height: 1.15;
}
.sidebar-logo-subtitle {
    font-size: 10.5px !important;
    color: var(--slate-dim) !important;
    text-transform: uppercase;
    letter-spacing: 1.6px;
    margin-top: 2px;
}

/* ── Navigation : libellés de section ── */
.nav-section-label {
    font-size: 10px !important;
    font-weight: 700 !important;
    color: var(--slate-dim) !important;
    text-transform: uppercase;
    letter-spacing: 1.8px;
    padding: 16px 4px 8px 4px;
}

/* ── Page header ── */
.page-header {
    margin-bottom: 26px;
    padding-bottom: 20px;
    border-bottom: 1px solid var(--border);
}
.page-eyebrow {
    font-size: 11px;
    font-weight: 700;
    color: var(--teal);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 8px;
}
.page-title {
    font-family: 'DM Serif Display', serif;
    font-size: 32px;
    font-weight: 400;
    color: var(--white);
    line-height: 1.2;
    letter-spacing: -0.5px;
}
.page-description {
    font-size: 13.5px;
    color: var(--slate);
    line-height: 1.6;
    margin-top: 10px;
    max-width: 820px;
}

/* ── KPI Cards ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 32px;
}
.kpi-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    position: relative;
    overflow: hidden;
}
.kpi-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
}
.kpi-label {
    font-size: 11px;
    font-weight: 600;
    color: var(--slate);
    text-transform: uppercase;
    letter-spacing: 1.2px;
}
.kpi-icon {
    width: 28px; height: 28px; border-radius: 7px;
    background: var(--teal-dim);
    color: var(--teal);
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700;
}
.kpi-value {
    font-family: 'DM Serif Display', serif;
    font-size: 27px;
    color: var(--white);
    line-height: 1;
}
.kpi-sub {
    font-size: 11.5px;
    color: var(--positive);
    margin-top: 8px;
    font-weight: 600;
}

/* ── Module Cards (Dashboard) ── */
.modules-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    margin-top: 8px;
}
.module-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 22px;
    position: relative;
    overflow: hidden;
    height: 100%;
    margin-bottom: 18px;
}
.module-card-number {
    font-size: 11px;
    font-weight: 700;
    color: var(--slate-dim);
    letter-spacing: 2px;
    margin-bottom: 12px;
}
.module-card-title {
    font-size: 15.5px;
    font-weight: 600;
    color: var(--white);
    margin-bottom: 6px;
    line-height: 1.3;
}
.module-card-method {
    font-size: 11.5px;
    color: var(--teal);
    font-weight: 600;
    margin-bottom: 10px;
}
.module-card-desc {
    font-size: 12.5px;
    color: var(--slate);
    line-height: 1.55;
}
.module-card-tag {
    display: inline-block;
    margin-top: 14px;
    padding: 4px 10px;
    background: var(--teal-dim);
    color: var(--teal);
    border-radius: 5px;
    font-size: 10.5px;
    font-weight: 700;
}

/* ── Section titles ── */
.section-title {
    font-size: 12.5px;
    font-weight: 700;
    color: var(--white);
    text-transform: uppercase;
    letter-spacing: 1.6px;
    margin-top: 24px;
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 2px solid var(--border);
}

/* ── Streamlit widget overrides ── */
[data-testid="stSidebarNav"] {display: none;}

/* Navigation par boutons dans la sidebar */
div.element-container:has(button[id^="nav_"]) {
    margin-bottom: -8px !important;
}
[data-testid="stSidebar"] .stButton > button {
    background-color: transparent !important;
    color: var(--slate) !important;
    border: none !important;
    border-left: 3px solid transparent !important;
    border-radius: 6px !important;
    padding: 9px 14px !important;
    width: 100% !important;
    text-align: left !important;
    justify-content: flex-start !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    transition: all 0.15s ease !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #1B2A3E !important;
    color: var(--ice) !important;
    border-left-color: #3B5470 !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #1B2A3E !important;
    color: var(--white) !important;
    border-left-color: var(--teal) !important;
    font-weight: 600 !important;
}

/* Métriques Streamlit natives (fallback) réhabillées en sombre */
[data-testid="stMetric"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
}
[data-testid="stMetricLabel"] { color: var(--slate) !important; }
[data-testid="stMetricValue"] { color: var(--white) !important; font-family: 'DM Serif Display', serif !important; }

/* Titres / textes Streamlit génériques dans le contenu principal */
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3 { color: var(--white) !important; font-family: 'DM Serif Display', serif !important; }
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] span { color: var(--ice); }
hr { border-color: var(--border) !important; }

/* ── Footer ── */
.app-footer {
    margin-top: 60px;
    padding-top: 20px;
    border-top: 1px solid var(--border);
    font-size: 11px;
    color: var(--slate-dim);
    display: flex;
    justify-content: space-between;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# IMPORT DES MODULES
# =====================================================
from module1_regression_ridge import afficher_module1
from module2_topsis import afficher_module2
from module3_modi import afficher_module3
from module4_stocks import afficher_module4
from module5_simplex import afficher_module5
from module6_markowitz import afficher_module6
from module7_medaf import afficher_module7

# =====================================================
# SIDEBAR — LOGO
# =====================================================
st.sidebar.markdown("""
    <div class="sidebar-logo">
        <div class="sidebar-logo-mark">C</div>
        <div>
            <div class="sidebar-logo-title">CashOptim</div>
            <div class="sidebar-logo-subtitle">Solution décisionnelle </div>
        </div>
    </div>
""", unsafe_allow_html=True)

# =====================================================
# SIDEBAR — NAVIGATION PAR BOUTONS (groupée par axe)
# =====================================================
NAV_STRUCTURE = [
    ("PILOTAGE", [("Accueil", "Vue d'ensemble")]),
    ("PRÉDIRE", [("Module 1 : Régression Ridge", "Prédiction des bénéfices")]),
    ("ACCÉLÉRER", [
        ("Module 2 : TOPSIS", "Sélection des fournisseurs"),
        ("Module 3 : Transport MODI", "Optimisation du transport"),
        ("Module 4 : Gestion des stocks", "Rotation des stocks"),
    ]),
    ("MAXIMISER", [("Module 5 : Simplexe", "Profit de production")]),
    ("VALORISER", [
        ("Module 6 : Markowitz", "Frontière efficiente"),
        ("Module 7 : MEDAF", "Coût du capital"),
    ]),
]

if "page" not in st.session_state:
    st.session_state.page = "Accueil"

for section_label, items in NAV_STRUCTURE:
    st.sidebar.markdown(f"<div class='nav-section-label'>{section_label}</div>", unsafe_allow_html=True)
    for key, sublabel in items:
        is_active = st.session_state.page == key
        if st.sidebar.button(key, key=f"nav_{key}", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.page = key
            st.rerun()

choix = st.session_state.page

st.sidebar.markdown("<div style='margin-top:18px; border-top:1px solid #1E2A3C;'></div>", unsafe_allow_html=True)

# Métadonnées du projet en bas de sidebar
st.sidebar.markdown("""
    <div style="font-size: 0.78rem; color: #4B5A73; line-height: 1.7; margin-top: 16px;">
        <strong style="color:#7C8BA6;">Projet Intégré S2</strong><br>
        • Recherche Opérationnelle<br>
        • Machine Learning<br>
        • Finance Quantitative
    </div>
""", unsafe_allow_html=True)

# =====================================================
# PAGE D'ACCUEIL
# =====================================================
if choix == "Accueil":
    st.markdown("""
        <div class="page-header">
            <div class="page-eyebrow">Pilotage</div>
            <div class="page-title">Vue d'ensemble</div>
            <div class="page-description">
                Synthèse des 4 axes d'optimisation de la trésorerie : prédiction, accélération des flux,
                maximisation du profit et valorisation des excédents.
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ---------- KPI cards (aperçu des 4 axes) ----------
    st.markdown("""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-label">Axe 1 : Prédire</div>
                    <div class="kpi-icon">↗</div>
                </div>
                <div class="kpi-value">Module 1</div>
                <div class="kpi-sub">Régression Ridge</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-label">Axe 2 : Accélérer</div>
                    <div class="kpi-icon">⏱</div>
                </div>
                <div class="kpi-value">Modules 2–4</div>
                <div class="kpi-sub">TOPSIS · MODI · Stocks</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-label">Axe 3 : Maximiser</div>
                    <div class="kpi-icon">⚙</div>
                </div>
                <div class="kpi-value">Module 5</div>
                <div class="kpi-sub">Simplexe</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-label">Axe 4 : Valoriser</div>
                    <div class="kpi-icon">◎</div>
                </div>
                <div class="kpi-value">Modules 6–7</div>
                <div class="kpi-sub">Markowitz · MEDAF</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-title'>Architecture analytique</div>", unsafe_allow_html=True)

    # ---------- Grille des 7 modules ----------
    modules_info = [
        ("01", "Régression Ridge", "Prédiction du bénéfice",
         "Prévision des bénéfices futurs à partir de l'analyse des variables financières et historiques.", "Module 1"),
        ("02", "TOPSIS", "Choix du fournisseur",
         "Arbitrage et sélection multicritère pour l'identification du meilleur fournisseur.", "Module 2"),
        ("03", "Transport MODI", "Minisation du coût",
         "Optimisation des flux de distribution et minimisation des coûts logistiques.", "Module 3"),
        ("04", "Gestion des stocks", "Analyse du stock",
         "Analyse des taux de rotation, seuils de commande et politiques de réapprovisionnement.", "Module 4"),
        ("05", "Simplexe", "Maximisation du profit",
         "Modélisation linéaire et maximisation de la marge opérationnelle sous contraintes de ressources.", "Module 5"),
        ("06", "Markowitz", "Portefeuille optimal via Markowitz",
         "Détermination de la frontière efficiente et construction du portefeuille d'actifs optimal.", "Module 6"),
        ("07", "MEDAF", "Portefeuille optimal via MEDAF",
         "Évaluation du coût du capital, mesure du risque systématique (Bêta) et des rendements attendus.", "Module 7"),
    ]

    cols = st.columns(3)
    for i, (num, title, method, desc, tag) in enumerate(modules_info):
        with cols[i % 3]:
            st.markdown(f"""
                <div class="module-card">
                    <div class="module-card-number">{num}</div>
                    <div class="module-card-title">{title}</div>
                    <div class="module-card-method">{method}</div>
                    <div class="module-card-desc">{desc}</div>
                    <div class="module-card-tag">{tag}</div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("""
        <div class="app-footer">
            <span>CashOptim </span>
            <span>Version système : v1.0.0</span>
        </div>
    """, unsafe_allow_html=True)

# =====================================================
# LOGIQUE DES MODULES
# =====================================================
else:
    PAGE_META = {
        "Module 1 : Régression Ridge": ("Axe 1 — Prédire", "Prédiction du bénéfice", "Régression Ridge", afficher_module1),
        "Module 2 : TOPSIS":            ("Axe 2 — Accélérer", "Sélection multicritère des fournisseurs", "TOPSIS", afficher_module2),
        "Module 3 : Transport MODI":    ("Axe 2 — Accélérer", "Optimisation du transport", "Algorithme de Modi", afficher_module3),
        "Module 4 : Gestion des stocks":("Axe 2 — Accélérer", "Gestion et rotation des stocks", "Analyse de rotation", afficher_module4),
        "Module 5 : Simplexe":          ("Axe 3 — Maximiser", "Optimisation du profit de production", "Méthode du Simplexe", afficher_module5),
        "Module 6 : Markowitz":         ("Axe 4 — Valoriser", "Frontière efficiente & portefeuille optimal", "Théorie de Markowitz", afficher_module6),
        "Module 7 : MEDAF":             ("Axe 4 — Valoriser", "Coût du capital & rendement attendu", "Modèle MEDAF (CAPM)", afficher_module7),
    }

    eyebrow, title, method, render_fn = PAGE_META[choix]
    st.markdown(f"""
        <div class="page-header">
            <div class="page-eyebrow">{eyebrow}</div>
            <div class="page-title">{title}</div>
            <div class="page-description">Méthode : {method}</div>
        </div>
    """, unsafe_allow_html=True)

    try:
        render_fn()
    except Exception as e:
        st.error(f"Une erreur est survenue lors du chargement du module : {e}")
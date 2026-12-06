import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
from sklearn.metrics import r2_score, mean_squared_error

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def calculer_regression_ridge(X, Y, lambda_val):
    """Calcule la régression Ridge et retourne les résultats."""
    scaler = StandardScaler()
    X_norm = scaler.fit_transform(X)

    model = Ridge(alpha=lambda_val)
    model.fit(X_norm, Y)

    Y_pred = model.predict(X_norm)
    r2 = r2_score(Y, Y_pred)
    rmse = np.sqrt(mean_squared_error(Y, Y_pred))

    return model, scaler, Y_pred, r2, rmse

def choisir_lambda(X, Y, lambdas):
    """Choisit le meilleur lambda par validation croisée."""
    scaler = StandardScaler()
    X_norm = scaler.fit_transform(X)
    scores = []
    for l in lambdas:
        model = Ridge(alpha=l)
        score = cross_val_score(model, X_norm, Y, cv=3, scoring='r2')
        scores.append(score.mean())
    meilleur_lambda = lambdas[np.argmax(scores)]
    return meilleur_lambda, scores

def predire_benefice(model, scaler, valeurs_X):
    """Prédit le bénéfice pour de nouvelles valeurs."""
    X_new = np.array(valeurs_X).reshape(1, -1)
    X_new_norm = scaler.transform(X_new)
    prediction = model.predict(X_new_norm)[0]
    return prediction

# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module1():
    st.title("Module 1 : Prédiction du Bénéfice")
    st.markdown("**Méthode : Régression Linéaire Ridge**")
    st.markdown("---")
    
    # ── Sidebar ──
    st.sidebar.header("Paramètres")
    lambda_auto = st.sidebar.checkbox("Choix automatique de lambda par validation croisée", value=True)
    if not lambda_auto:
        lambda_val = st.sidebar.slider("Valeur de lambda", 0.01, 10.0, 1.0, step=0.01)
    else:
        lambda_val = None

    # ── Source des données ──
    st.subheader("Source des données")
    source = st.radio("Comment souhaitez-vous saisir les données ?",
                      ["Saisie manuelle", "Importer un fichier CSV/Excel"])

    df = None

    # ── Saisie manuelle ──
    if source == "Saisie manuelle":
        st.markdown("### Saisie manuelle des données")

        noms_variables = st.text_input(
            "Noms des variables X (séparées par des virgules)",
            value="Chiffre_affaires,Couts_production,Charges_financieres,Impots,Delais_paiement,Coûts_transport,Frais_marketing,Nombre_clients"
        )
        noms_variables = [v.strip() for v in noms_variables.split(",")]
        
        n_obs = st.number_input("Nombre d'observations", min_value=3, max_value=100, value=10)

        st.markdown("#### Entrez vos données :")
        colonnes = noms_variables + ["Bénéfice (Y)"]
        
        # Saisie par défaut calibrée pour 10 lignes
        data_initiale = np.array([
            [150000, 65000, 35000, 12000, 30, 4500, 8000, 1200, 25500],
            [95000,  42000, 25000, 6000,  45, 3100, 5000,  850,  13900],
            [220000, 95000, 50000, 22000, 15, 6800, 15000, 2100, 31200],
            [110000, 50000, 30000, 8000,  60, 3800, 6500,  980,  11700],
            [180000, 78000, 42000, 15000, 30, 5200, 11000, 1600, 28800],
            [130000, 58000, 32000, 10000, 45, 4100, 7500,  1150, 18400],
            [85000,  38000, 22000, 5000,  30, 2900, 4000,  700,  13100],
            [250000, 110000, 55000, 26000, 15, 7500, 18000, 2400, 33500],
            [165000, 72000, 38000, 14000, 60, 4900, 9500,  1450, 26600],
            [200000, 88000, 45000, 18000, 45, 6000, 13000, 1850, 30000]
        ])
        
        if int(n_obs) <= 10:
            matrice_data = data_initiale[:int(n_obs), :len(colonnes)]
        else:
            extra_rows = np.zeros((int(n_obs) - 10, len(colonnes)))
            matrice_data = np.vstack([data_initiale, extra_rows])

        data_vide = pd.DataFrame(matrice_data, columns=colonnes)
        df_edit = st.data_editor(data_vide, num_rows="fixed", use_container_width=True)
        df = df_edit

    # ── Import fichier ──
    else:
        st.markdown("### Importer un fichier")
        st.info("Le fichier doit contenir les colonnes X et une colonne Bénéfice (Y).")
        fichier = st.file_uploader("Choisir un fichier CSV ou Excel", type=["csv", "xlsx"])

        if fichier is not None:
            if fichier.name.endswith(".csv"):
                df = pd.read_csv(fichier)
            else:
                df = pd.read_excel(fichier)
            st.success(f"Fichier chargé : {df.shape[0]} observations")
            st.dataframe(df, use_container_width=True)

    # ── Traitement Algorithmique ──
    if df is not None:
        st.markdown("---")
        if st.button("Calculer et Entraîner le Modèle Ridge", type="primary"):
            st.session_state.model_trained = True
            st.session_state.df_back = df

    # Si le modèle est calculé, affichage des résultats et du formulaire stable
    if st.session_state.get('model_trained', False):
        try:
            current_df = st.session_state.df_back
            
            if "Bénéfice (Y)" in current_df.columns:
                col_Y = "Bénéfice (Y)"
            elif "Benefice" in current_df.columns:
                col_Y = "Benefice"
            else:
                col_Y = current_df.columns[-1]
                
            cols_X = [c for c in current_df.columns if c != col_Y]

            X = current_df[cols_X].values.astype(float)
            Y = current_df[col_Y].values.astype(float)

            lambdas = [0.001, 0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
            if lambda_auto:
                lambda_val, scores_cv = choisir_lambda(X, Y, lambdas)
                st.info(f"Meilleur lambda sélectionné automatiquement : {lambda_val}")
            else:
                lambda_val = lambda_val if lambda_val else 1.0
                _, scores_cv = choisir_lambda(X, Y, lambdas)

            model, scaler, Y_pred, r2, rmse = calculer_regression_ridge(X, Y, lambda_val)

            # Affichage des métriques
            st.subheader("Performances globales de l'algorithme")
            c1, c2, c3 = st.columns(3)
            c1.metric("R² (Précision globale)", f"{r2:.4f}")
            c2.metric("RMSE (Écart-type de l'erreur)", f"{rmse:.2f} DH")
            c3.metric("Pénalisation lambda retenue", f"{lambda_val}")

            # Formule mathématique
            formule = f"Ŷ = {model.intercept_:.2f}"
            for nom, coef in zip(cols_X, model.coef_):
                signe = "+" if coef >= 0 else "-"
                formule += f" {signe} {abs(coef):.4f}·{nom}"
            st.markdown("**Équation de régression extraite :**")
            st.code(formule)

            # Formulaire de simulation Anti-Refresh
            st.markdown("---")
            st.subheader("Module de Simulation Temporelle (Saisie Stable)")
            
            with st.form(key="form_anti_refresh"):
                cc1, cc2, cc3 = st.columns(3)
                with cc1:
                    ca = cc1.number_input("Chiffre d'Affaires (DH)", value=150000)
                    cp = cc1.number_input("Coût de Production (DH)", value=65000)
                    sl = cc1.number_input("Salaire des Employés (DH)", value=35000)
                with cc2:
                    imp = cc2.number_input("Impôt Entreprise (DH)", value=12000)
                    tr = cc2.number_input("Coût de Transport (DH)", value=4500)
                    mk = cc2.number_input("Frais Marketing (DH)", value=8000)
                with cc3:
                    dl = cc3.number_input("Délai Paiement (Jours)", value=30)
                    cl = cc3.number_input("Nombre de Clients", value=1200)

                bouton_validation = st.form_submit_button("Lancer la prédiction unifiée")

            if bouton_validation:
                valeurs_nouvelles = [ca, cp, sl, imp, dl, tr, mk, cl]
                valeurs_nouvelles = valeurs_nouvelles[:len(cols_X)]
                
                res_pred = predire_benefice(model, scaler, valeurs_nouvelles)
                st.success(f"Bénéfice Net Prédit par le Modèle Ridge : {res_pred:,.2f} DH")

        except Exception as e:
            st.error(f"Erreur d'exécution : {str(e)}")

if __name__ == "__main__":
    if 'model_trained' not in st.session_state:
        st.session_state.model_trained = False
    afficher_module1()
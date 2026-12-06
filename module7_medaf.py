import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from scipy.optimize import minimize
from scipy.stats import linregress
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def calculer_beta(rendements_actif, rendements_marche):
    """
    Calcule le beta d'un actif par régression linéaire.
    beta = Cov(ri, rm) / Var(rm)
    """
    slope, intercept, r_value, p_value, std_err = linregress(
        rendements_marche, rendements_actif
    )
    return slope, intercept, r_value**2


def calculer_rendement_medaf(beta, taux_sf, rendement_marche):
    """
    Calcule le rendement espéré via le MEDAF.
    E(Ri) = Rf + beta_i * [E(Rm) - Rf]
    """
    prime_risque = rendement_marche - taux_sf
    return taux_sf + beta * prime_risque


def evaluer_actif(rendement_reel, rendement_medaf):
    """
    Evalue si un actif est surévalué, sous-évalué ou correctement évalué.
    Alpha = rendement réel - rendement MEDAF
    """
    alpha = rendement_reel - rendement_medaf
    if alpha > 0.001:
        return alpha, "sous_evalue"
    elif alpha < -0.001:
        return alpha, "surevalue"
    else:
        return alpha, "neutre"


def optimiser_portefeuille_final(rendements_esp, matrice_cov, taux_sf, alpha_invest):
    """
    Optimise le portefeuille tangent et le combine avec l'actif sans risque.
    """
    n = len(rendements_esp)

    def neg_sharpe(w):
        r = np.dot(w, rendements_esp)
        sigma = np.sqrt(np.dot(w.T, np.dot(matrice_cov, w)))
        return -(r - taux_sf) / sigma if sigma > 0 else 0

    contraintes = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
    bornes = [(0, 1) for _ in range(n)]
    poids_init = np.ones(n) / n

    res = minimize(neg_sharpe, poids_init, method='SLSQP',
                   bounds=bornes, constraints=contraintes)

    poids_tangent = res.x if res.success else poids_init
    r_tangent = np.dot(poids_tangent, rendements_esp)
    sigma_tangent = np.sqrt(np.dot(poids_tangent.T, np.dot(matrice_cov, poids_tangent)))
    sharpe_tangent = (r_tangent - taux_sf) / sigma_tangent if sigma_tangent > 0 else 0

    # Portefeuille final
    r_final = alpha_invest * r_tangent + (1 - alpha_invest) * taux_sf
    sigma_final = alpha_invest * sigma_tangent
    sharpe_final = (r_final - taux_sf) / sigma_final if sigma_final > 0 else 0

    return poids_tangent, r_tangent, sigma_tangent, sharpe_tangent, r_final, sigma_final, sharpe_final


# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module7():
    st.title(" Module 7 : Estimation des Rendements & Portefeuille Optimal")
    st.markdown("**Méthode : MEDAF (Modèle d'Évaluation Des Actifs Financiers)**")
    st.markdown("---")

    # ── Explication ──
    with st.expander("️ Formules MEDAF"):
        st.markdown("""
        **Beta d'un actif :**
        $$\\beta_i = \\frac{\\text{Cov}(r_i, r_m)}{\\text{Var}(r_m)}$$
        
        **Rendement espéré MEDAF :**
        $$E(R_i) = R_f + \\beta_i \\left[ E(R_m) - R_f \\right]$$
        
        **Droite du Marché des Capitaux (CML) :**
        $$E(R_p) = R_f + \\frac{E(R_T) - R_f}{\\sigma_T} \\cdot \\sigma_p$$
        
        **Portefeuille final :**
        $$E(R_{final}) = \\alpha \\cdot E(R_T) + (1-\\alpha) \\cdot R_f$$
        $$\\sigma_{final} = \\alpha \\cdot \\sigma_T$$
        
        **Interprétation du Beta :**
        - $\\beta = 0$ → Actif sans risque
        - $\\beta = 1$ → Suit parfaitement le marché
        - $\\beta > 1$ → Plus volatile que le marché
        - $\\beta < 1$ → Moins volatile que le marché
        """)

    # ── Paramètres ──
    st.sidebar.header("️ Paramètres du marché")
    taux_sf = st.sidebar.number_input("Taux sans risque Rf (%)",
                                       min_value=0.0, max_value=20.0,
                                       value=3.0, step=0.1) / 100
    rendement_marche = st.sidebar.number_input("Rendement du marché E(Rm) (%)",
                                                min_value=0.0, max_value=50.0,
                                                value=10.0, step=0.1) / 100
    alpha_invest = st.sidebar.slider("Proportion α dans le portefeuille tangent",
                                      0.0, 1.0, 0.7, step=0.05)

    prime_risque = rendement_marche - taux_sf
    st.sidebar.metric("Prime de risque du marché", f"{prime_risque*100:.2f}%")

    # ── Source des données ──
    st.subheader(" Source des données")
    source = st.radio("Comment souhaitez-vous saisir les données ?",
                      ["Saisie manuelle (Beta connu)", 
                       "Saisie manuelle (rendements historiques)",
                       "Importer un fichier CSV/Excel"])

    noms_actifs = []
    betas = []
    rendements_reels = []
    rendements_historiques = None
    rendements_marche_hist = None

    # ── Mode 1 : Beta connu ──
    if source == "Saisie manuelle (Beta connu)":
        st.markdown("#### ️ Configuration")
        n_actifs = st.number_input("Nombre d'actifs", min_value=2, max_value=10, value=3)

        st.markdown("#### ️ Données des actifs")
        st.info("Entrez le Beta et le rendement réel observé de chaque actif.")

        data_vide = pd.DataFrame({
            'Actif': [f"Action {chr(65+i)}" for i in range(int(n_actifs))],
            'Beta (β)': [1.5, 0.8, 1.2][:int(n_actifs)] + [1.0] * max(0, int(n_actifs)-3),
            'Rendement réel observé (%)': [13.0, 9.0, 11.0][:int(n_actifs)] + [10.0] * max(0, int(n_actifs)-3)
        })
        df_edit = st.data_editor(data_vide, num_rows="fixed", use_container_width=True)

        noms_actifs = df_edit['Actif'].tolist()
        betas = df_edit['Beta (β)'].tolist()
        rendements_reels = (df_edit['Rendement réel observé (%)'] / 100).tolist()

    # ── Mode 2 : Rendements historiques ──
    elif source == "Saisie manuelle (rendements historiques)":
        st.markdown("#### ️ Configuration")
        col1, col2 = st.columns(2)
        with col1:
            n_actifs = st.number_input("Nombre d'actifs", min_value=2, max_value=10, value=3)
        with col2:
            n_periodes = st.number_input("Nombre de périodes", min_value=5, max_value=60, value=12)

        st.markdown("####  Noms des actifs")
        noms_actifs = []
        cols_a = st.columns(min(int(n_actifs), 4))
        for i in range(int(n_actifs)):
            nom = cols_a[i % 4].text_input(f"Actif {i+1}",
                value=["Action A", "Action B", "Action C"][i] if i < 3 else f"Actif {i+1}",
                key=f"anom7_{i}")
            noms_actifs.append(nom)

        st.markdown("#### ️ Rendements historiques des actifs (%)")
        np.random.seed(42)
        data_actifs = pd.DataFrame(
            np.round(np.random.randn(int(n_periodes), int(n_actifs)) * 5 + 1.5, 2),
            columns=noms_actifs,
            index=[f"Période {t+1}" for t in range(int(n_periodes))]
        )
        df_actifs = st.data_editor(data_actifs, use_container_width=True)

        st.markdown("#### ️ Rendements historiques du marché (%)")
        data_marche = pd.DataFrame(
            np.round(np.random.randn(int(n_periodes)) * 4 + 1.0, 2),
            columns=['Marché'],
            index=[f"Période {t+1}" for t in range(int(n_periodes))]
        )
        df_marche = st.data_editor(data_marche, use_container_width=True)

        rendements_historiques = df_actifs / 100
        rendements_marche_hist = df_marche['Marché'].values / 100

    # ── Mode 3 : Import fichier ──
    else:
        st.info("""Le fichier Excel doit contenir :
        - Feuille 1 : Rendements historiques des actifs (actifs en colonnes)
        - Feuille 2 : Rendements du marché (une colonne 'Marche')""")
        fichier = st.file_uploader("Choisir un fichier Excel", type=["xlsx"])
        if fichier is not None:
            df_actifs = pd.read_excel(fichier, sheet_name=0, index_col=0)
            df_marche = pd.read_excel(fichier, sheet_name=1, index_col=0)
            rendements_historiques = df_actifs / 100
            rendements_marche_hist = df_marche.iloc[:, 0].values / 100
            noms_actifs = list(df_actifs.columns)
            st.success(" Fichier chargé avec succès")
            st.dataframe(df_actifs, use_container_width=True)

    # ── Lancement ──
    pret = (
        (source == "Saisie manuelle (Beta connu)" and len(noms_actifs) > 0) or
        (source != "Saisie manuelle (Beta connu)" and rendements_historiques is not None)
    )

    if pret and st.button(" Lancer l'analyse MEDAF", type="primary"):
        try:
            # ── Calcul des Betas si rendements historiques ──
            if source != "Saisie manuelle (Beta connu)":
                betas = []
                r2_values = []
                rendements_reels = []

                for actif in noms_actifs:
                    r_actif = rendements_historiques[actif].values
                    beta, intercept, r2 = calculer_beta(r_actif, rendements_marche_hist)
                    betas.append(beta)
                    r2_values.append(r2)
                    rendements_reels.append(r_actif.mean())

            # ── Rendements MEDAF ──
            rendements_medaf = [
                calculer_rendement_medaf(b, taux_sf, rendement_marche)
                for b in betas
            ]

            # ── Évaluation des actifs ──
            evaluations = [
                evaluer_actif(rr, rm)
                for rr, rm in zip(rendements_reels, rendements_medaf)
            ]
            alphas = [e[0] for e in evaluations]
            statuts = [e[1] for e in evaluations]

            # ── Résultats MEDAF ──
            st.markdown("---")
            st.subheader(" Résultats MEDAF")

            resultats_df = pd.DataFrame({
                'Actif': noms_actifs,
                'Beta (β)': [round(b, 3) for b in betas],
                'Rendement MEDAF E(Ri) (%)': [round(r*100, 3) for r in rendements_medaf],
                'Rendement réel (%)': [round(r*100, 3) for r in rendements_reels],
                'Alpha (α) (%)': [round(a*100, 3) for a in alphas],
                'Évaluation': statuts
            })
            st.dataframe(resultats_df, use_container_width=True)

            # ── Métriques clés ──
            col1, col2, col3 = st.columns(3)
            col1.metric("Taux sans risque Rf", f"{taux_sf*100:.2f}%")
            col2.metric("Rendement marché E(Rm)", f"{rendement_marche*100:.2f}%")
            col3.metric("Prime de risque", f"{prime_risque*100:.2f}%")

            # ── Graphique SML ──
            st.markdown("---")
            st.subheader(" Droite du Marché des Titres (SML)")

            beta_range = np.linspace(
                min(0, min(betas) - 0.3),
                max(betas) + 0.5, 100
            )
            sml = taux_sf + beta_range * prime_risque

            fig = go.Figure()

            # SML
            fig.add_trace(go.Scatter(
                x=beta_range, y=sml * 100,
                mode='lines',
                line=dict(color='blue', width=2),
                name='SML (Droite du Marché des Titres)'
            ))

            # Actifs
            couleurs_actifs = []
            for statut in statuts:
                if 'sous_evalue' in statut:
                    couleurs_actifs.append('green')
                elif 'surevalue' in statut:
                    couleurs_actifs.append('red')
                else:
                    couleurs_actifs.append('orange')

            fig.add_trace(go.Scatter(
                x=betas,
                y=[r*100 for r in rendements_reels],
                mode='markers+text',
                marker=dict(color=couleurs_actifs, size=14,
                           line=dict(color='black', width=1)),
                text=noms_actifs,
                textposition='top center',
                name='Actifs (rendement réel)'
            ))

            # Actif sans risque
            fig.add_trace(go.Scatter(
                x=[0], y=[taux_sf * 100],
                mode='markers',
                marker=dict(color='black', size=12, symbol='square'),
                name=f'Actif sans risque (Rf={taux_sf*100:.1f}%)'
            ))

            # Marché
            fig.add_trace(go.Scatter(
                x=[1], y=[rendement_marche * 100],
                mode='markers',
                marker=dict(color='purple', size=12, symbol='diamond'),
                name=f'Marché (β=1, E(Rm)={rendement_marche*100:.1f}%)'
            ))

            fig.update_layout(
                title="Security Market Line (SML) — MEDAF",
                xaxis_title="Beta (β)",
                yaxis_title="Rendement espéré (%)",
                hovermode='closest',
                height=500,
                showlegend=True
            )
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("""
            **Légende :**
            -  **Au-dessus de la SML** → Actif sous-évalué (alpha > 0) → Opportunité d'achat
            -  **En-dessous de la SML** → Actif surévalué (alpha < 0) → À éviter
            -  **Sur la SML** → Correctement évalué
            """)

            # ── Graphique Beta ──
            st.markdown("####  Comparaison des Betas")
            fig2, ax = plt.subplots(figsize=(10, 4))
            couleurs_bar = ['green' if '' in s else 'red' if '' in s else 'orange'
                           for s in statuts]
            bars = ax.bar(noms_actifs, betas, color=couleurs_bar, edgecolor='white', alpha=0.8)
            ax.axhline(y=1, color='blue', linestyle='--', label='β = 1 (marché)')
            ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            ax.set_ylabel("Beta (β)")
            ax.set_title("Beta des actifs")
            ax.legend()
            for bar, beta in zip(bars, betas):
                ax.text(bar.get_x() + bar.get_width()/2,
                       bar.get_height() + 0.02,
                       f"β={beta:.2f}", ha='center', fontsize=9)
            plt.tight_layout()
            st.pyplot(fig2)

            # ── Régression Beta (si rendements historiques) ──
            if source != "Saisie manuelle (Beta connu)":
                st.markdown("---")
                st.subheader(" Régressions Beta (caractéristiques)")
                fig3, axes = plt.subplots(
                    1, len(noms_actifs),
                    figsize=(5 * len(noms_actifs), 4)
                )
                if len(noms_actifs) == 1:
                    axes = [axes]

                for i, actif in enumerate(noms_actifs):
                    r_actif = rendements_historiques[actif].values
                    rm = rendements_marche_hist
                    beta_i = betas[i]
                    intercept_i = np.mean(r_actif) - beta_i * np.mean(rm)

                    axes[i].scatter(rm * 100, r_actif * 100,
                                   color='steelblue', alpha=0.7, s=50)
                    x_line = np.linspace(min(rm), max(rm), 100)
                    y_line = intercept_i + beta_i * x_line
                    axes[i].plot(x_line * 100, y_line * 100,
                                color='red', linewidth=2, label=f"β={beta_i:.2f}")
                    axes[i].set_xlabel("Rendement marché (%)")
                    axes[i].set_ylabel("Rendement actif (%)")
                    axes[i].set_title(f"{actif}\nβ={beta_i:.2f}, R²={r2_values[i]:.2f}")
                    axes[i].legend()
                    axes[i].grid(True, alpha=0.3)

                plt.tight_layout()
                st.pyplot(fig3)

            # ── Portefeuille optimal avec MEDAF + Markowitz ──
            st.markdown("---")
            st.subheader(" Portefeuille Optimal (MEDAF → Markowitz)")
            st.markdown("""
            On utilise les **rendements espérés estimés par le MEDAF** comme inputs
            du modèle de Markowitz pour construire le portefeuille tangent optimal.
            """)

            # Construire matrice de covariance à partir des betas
            variance_marche = (rendement_marche * 0.15) ** 2  # approximation
            sigma_residuels = [0.05] * len(noms_actifs)

            cov_matrix = np.zeros((len(noms_actifs), len(noms_actifs)))
            for i in range(len(noms_actifs)):
                for j in range(len(noms_actifs)):
                    if i == j:
                        cov_matrix[i][j] = (betas[i]**2 * variance_marche +
                                           sigma_residuels[i]**2)
                    else:
                        cov_matrix[i][j] = betas[i] * betas[j] * variance_marche

            rendements_medaf_array = np.array(rendements_medaf)

            (poids_tangent, r_tangent, sigma_tangent,
             sharpe_tangent, r_final, sigma_final,
             sharpe_final) = optimiser_portefeuille_final(
                rendements_medaf_array, cov_matrix, taux_sf, alpha_invest
            )

            # Résultats portefeuille
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("** Portefeuille Tangent**")
                st.metric("Rendement", f"{r_tangent*100:.3f}%")
                st.metric("Risque (σ)", f"{sigma_tangent*100:.3f}%")
                st.metric("Ratio de Sharpe", f"{sharpe_tangent:.3f}")

            with col2:
                st.markdown(f"** Portefeuille Final (α={alpha_invest})**")
                st.metric("Rendement", f"{r_final*100:.3f}%")
                st.metric("Risque (σ)", f"{sigma_final*100:.3f}%")
                st.metric("Ratio de Sharpe", f"{sharpe_final:.3f}")

            # Allocation finale
            st.markdown("####  Allocation finale du portefeuille")
            alloc_df = pd.DataFrame({
                'Composante': noms_actifs + ['Actif sans risque'],
                'Poids dans portefeuille tangent (%)': list((poids_tangent*100).round(2)) + [0],
                'Poids final (%)': list((poids_tangent * alpha_invest * 100).round(2)) + [round((1-alpha_invest)*100, 2)],
                'Rendement MEDAF (%)': [round(r*100, 3) for r in rendements_medaf] + [round(taux_sf*100, 3)],
                'Beta (β)': [round(b, 3) for b in betas] + [0.0]
            })
            st.dataframe(alloc_df, use_container_width=True)

            # CML interactive
            st.markdown("####  Capital Market Line (CML)")
            sigma_range = np.linspace(0, sigma_tangent * 1.5, 100)
            r_cml = taux_sf + (sharpe_tangent) * sigma_range

            fig4 = go.Figure()
            fig4.add_trace(go.Scatter(
                x=sigma_range * 100, y=r_cml * 100,
                mode='lines', line=dict(color='blue', width=2),
                name='CML'
            ))
            fig4.add_trace(go.Scatter(
                x=[0], y=[taux_sf * 100],
                mode='markers',
                marker=dict(color='black', size=10, symbol='square'),
                name=f'Actif sans risque ({taux_sf*100:.1f}%)'
            ))
            fig4.add_trace(go.Scatter(
                x=[sigma_tangent * 100], y=[r_tangent * 100],
                mode='markers',
                marker=dict(color='gold', size=15, symbol='star'),
                name=f'Portefeuille Tangent'
            ))
            fig4.add_trace(go.Scatter(
                x=[sigma_final * 100], y=[r_final * 100],
                mode='markers',
                marker=dict(color='red', size=12, symbol='circle'),
                name=f'Portefeuille Final (α={alpha_invest})'
            ))
            fig4.update_layout(
                title="Capital Market Line (CML)",
                xaxis_title="Risque σ (%)",
                yaxis_title="Rendement espéré (%)",
                height=450
            )
            st.plotly_chart(fig4, use_container_width=True)

            # ── Export ──
            st.markdown("---")
            csv = alloc_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label=" Télécharger l'allocation MEDAF (CSV)",
                data=csv,
                file_name="portefeuille_medaf.csv",
                mime='text/csv'
            )

        except Exception as e:
            st.error(f" Erreur : {str(e)}")
            st.info("Vérifiez que les données sont correctement saisies.")


# ─────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    afficher_module7()
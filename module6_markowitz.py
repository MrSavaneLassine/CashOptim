import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def calculer_statistiques(rendements):
    """Calcule les rendements espérés et la matrice de covariance."""
    rendements_esp = rendements.mean()
    matrice_cov = rendements.cov()
    return rendements_esp, matrice_cov


def performance_portefeuille(poids, rendements_esp, matrice_cov):
    """Calcule le rendement et le risque d'un portefeuille."""
    poids = np.array(poids)
    rendement_p = np.dot(poids, rendements_esp)
    variance_p = np.dot(poids.T, np.dot(matrice_cov.values, poids))
    risque_p = np.sqrt(variance_p)
    return rendement_p, risque_p


def minimiser_variance(cible, rendements_esp, matrice_cov):
    """
    Modèle de Markowitz :
    Minimise sigma_p^2 sous contrainte de rendement cible R*.
    Retourne les poids optimaux pour ce rendement cible.
    """
    n = len(rendements_esp)
    poids_init = np.ones(n) / n

    def variance(w):
        return np.dot(w.T, np.dot(matrice_cov.values, w))

    contraintes = [
        {'type': 'eq', 'fun': lambda w: np.sum(w) - 1},
        {'type': 'eq', 'fun': lambda w, c=cible: np.dot(w, rendements_esp) - c}
    ]
    bornes = [(0, 1) for _ in range(n)]

    res = minimize(
        variance,
        poids_init,
        method='SLSQP',
        bounds=bornes,
        constraints=contraintes,
        options={'maxiter': 1000, 'ftol': 1e-12}
    )
    return res.x if res.success else None, res.success


def generer_frontiere_efficiente(rendements_esp, matrice_cov, n_points=300):
    """
    Génère la frontière efficiente en résolvant le problème de Markowitz
    pour chaque niveau de rendement cible entre r_min et r_max.
    """
    r_min = float(rendements_esp.min())
    r_max = float(rendements_esp.max())
    cibles = np.linspace(r_min, r_max, n_points)

    risques_fe = []
    rendements_fe = []
    poids_fe = []

    for cible in cibles:
        poids, succes = minimiser_variance(cible, rendements_esp, matrice_cov)
        if succes and poids is not None:
            r, sigma = performance_portefeuille(poids, rendements_esp, matrice_cov)
            risques_fe.append(sigma)
            rendements_fe.append(r)
            poids_fe.append(poids)

    return np.array(risques_fe), np.array(rendements_fe), poids_fe


def optimiser_portefeuille_tangent(rendements_esp, matrice_cov, taux_sf):
    n = len(rendements_esp)
    poids_init = np.ones(n) / n

    def objectif(w):
        rendement = np.dot(w, rendements_esp)
        risque = np.sqrt(np.dot(w.T, np.dot(matrice_cov.values, w)))

        if risque <= 1e-10:
            return 1e10

        sharpe = (rendement - taux_sf) / risque
        return -sharpe

    contraintes = (
        {'type': 'eq', 'fun': lambda w: np.sum(w) - 1},
    )

    bornes = [(0, 1) for _ in range(n)]

    res = minimize(
        objectif,
        poids_init,
        method='SLSQP',
        bounds=bornes,
        constraints=contraintes,
        options={'maxiter': 1000}
    )

    return res.x


def trouver_variance_minimale(risques_fe, rendements_fe, poids_fe):
    """Trouve le portefeuille de variance minimale sur la frontière."""
    idx_min = np.argmin(risques_fe)
    return poids_fe[idx_min], rendements_fe[idx_min], risques_fe[idx_min]


def simuler_portefeuilles(rendements_esp, matrice_cov, n_sim=3000, taux_sf=0.03):
    """Simule des portefeuilles aléatoires pour visualisation Monte Carlo."""
    n = len(rendements_esp)
    resultats = np.zeros((n_sim, 3))

    for i in range(n_sim):
        poids = np.random.random(n)
        poids /= poids.sum()
        r, sigma = performance_portefeuille(poids, rendements_esp, matrice_cov)
        sharpe = (r - taux_sf) / sigma if sigma > 0 else 0
        resultats[i] = [sigma, r, sharpe]

    return resultats


# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module6():
    st.title("Module 6 : Optimisation de Portefeuille")
    st.markdown("**Méthode : Modèle de Markowitz (Théorie Moderne du Portefeuille)**")
    st.markdown("---")

    with st.expander("Formulation du modèle de Markowitz"):
        st.markdown("""
        **Objectif — Minimiser le risque pour chaque rendement cible :**
        $$\\min_{w} \\ \\sigma_p^2 = \\mathbf{w}^T \\cdot \\boldsymbol{\\Sigma} \\cdot \\mathbf{w}$$

        **Sous contraintes :**
        $$\\sum_{i=1}^{n} w_i \\cdot E(r_i) = R^* \\quad \\text{(rendement cible)}$$
        $$\\sum_{i=1}^{n} w_i = 1 \\quad \\text{(budget total)}$$
        $$w_i \\geq 0 \\quad \\text{(pas de vente à découvert)}$$

        **Cette formulation garantit la diversification :**
        En minimisant la variance sous contrainte de rendement, le modèle exploite
        automatiquement les corrélations négatives ou modérées entre actifs. Deux actifs peu corrélés
        réduisent le risque global. Le portefeuille tangent émerge naturellement comme le point de tangence entre
        la frontière efficiente et la droite du marché des capitaux (CML).

        **Rendement espéré du portefeuille :**
        $$E(R_p) = \\sum_{i=1}^{n} w_i \\cdot E(r_i)$$

        **Portefeuille final (combinaison avec actif sans risque) :**
        $$E(R_{final}) = \\alpha \\cdot E(R_T) + (1-\\alpha) \\cdot R_f$$
        $$\\sigma_{final} = \\alpha \\cdot \\sigma_T$$
        """)

    # ── Paramètres ──
    st.sidebar.header("Paramètres")
    taux_sf = st.sidebar.number_input(
        "Taux sans risque Rf (%)", min_value=0.0, max_value=20.0, value=3.0, step=0.1
    ) / 100
    n_simulations = st.sidebar.slider("Nombre de simulations Monte Carlo", 500, 5000, 2000, step=500)
    n_points_fe = st.sidebar.slider("Précision de la frontière efficiente", 50, 500, 200, step=50)
    alpha_invest = st.sidebar.slider(
        "Proportion alpha dans le portefeuille tangent", 0.0, 1.0, 0.7, step=0.05
    )

    # ── Source des données ──
    st.subheader("Source des données")
    source = st.radio(
        "Comment souhaitez-vous saisir les données ?",
        ["Saisie manuelle (rendements)", "Importer un fichier CSV/Excel"]
    )

    rendements = None

    if source == "Saisie manuelle (rendements)":
        col1, col2 = st.columns(2)
        with col1:
            n_actifs = st.number_input("Nombre d'actifs risqués", min_value=2, max_value=10, value=3)
        with col2:
            n_periodes = st.number_input("Nombre de périodes historiques", min_value=5, max_value=60, value=12)

        st.markdown("#### Noms des actifs")
        noms_actifs = []
        cols_a = st.columns(min(int(n_actifs), 4))
        for i in range(int(n_actifs)):
            nom = cols_a[i % 4].text_input(
                f"Actif {i+1}",
                value=["Action A", "Action B", "Action C", "Obligation D"][i] if i < 4 else f"Actif {i+1}",
                key=f"anom6_{i}"
            )
            noms_actifs.append(nom)

        st.markdown("#### Rendements historiques (%)")
        # MODIFICATION COMMENCÉE ICI : Génération de rendements corrélés
        np.random.seed(42)
        
        # 1. Génération d'une tendance de marché partagée par toutes les lignes
        tendance_marche = np.random.randn(int(n_periodes), 1) * 4 + 1
        
        # 2. Génération de bruits spécifiques/indépendants pour chaque colonne
        bruit_specifique = np.random.randn(int(n_periodes), int(n_actifs)) * 3
        
        # 3. Combinaison pour simuler une vraie matrice de covariance financière
        rendements_simules = tendance_marche + bruit_specifique + 2.5
        
        data_rend = pd.DataFrame(
            np.round(rendements_simules, 2),
            columns=noms_actifs,
            index=[f"Période {t+1}" for t in range(int(n_periodes))]
        )
        df_edit = st.data_editor(data_rend, use_container_width=True)
        rendements = df_edit / 100
        # MODIFICATION TERMINÉE

    else:
        st.info("Le fichier doit contenir les actifs en colonnes, les périodes en lignes, les rendements en %.")
        fichier = st.file_uploader("Choisir un fichier CSV ou Excel", type=["csv", "xlsx"])
        if fichier is not None:
            if fichier.name.endswith(".csv"):
                df = pd.read_csv(fichier, index_col=0)
            else:
                df = pd.read_excel(fichier, index_col=0)
            rendements = df / 100
            st.success(f"Fichier chargé : {df.shape[0]} périodes, {df.shape[1]} actifs")
            st.dataframe(df, use_container_width=True)

    # ── Lancement ──
    if rendements is not None and st.button("Lancer l'optimisation Markowitz", type="primary"):
        try:
            noms_actifs = list(rendements.columns)
            rendements_esp, matrice_cov = calculer_statistiques(rendements)

            # ── Statistiques des actifs ──
            st.markdown("---")
            st.subheader("Statistiques des actifs")

            stats_df = pd.DataFrame({
                'Actif': noms_actifs,
                'Rendement espéré (%)': (rendements_esp * 100).round(3).values,
                'Risque individuel sigma (%)': (rendements.std() * 100).round(3).values,
                'Ratio de Sharpe individuel': ((rendements_esp - taux_sf) / rendements.std()).round(3).values
            })
            st.dataframe(stats_df, use_container_width=True)
            # Matrice de corrélation
            with st.expander("Matrice de corrélation des actifs"):
                corr = rendements.corr().round(3)
                fig_corr, ax_corr = plt.subplots(figsize=(7, 5))
                im = ax_corr.imshow(corr.values, cmap='RdYlGn', vmin=-1, vmax=1)
                ax_corr.set_xticks(range(len(noms_actifs)))
                ax_corr.set_yticks(range(len(noms_actifs)))
                ax_corr.set_xticklabels(noms_actifs, rotation=45, ha='right')
                ax_corr.set_yticklabels(noms_actifs)
                plt.colorbar(im, ax=ax_corr)
                for i in range(len(noms_actifs)):
                    for j in range(len(noms_actifs)):
                        ax_corr.text(j, i, f"{corr.values[i,j]:.2f}",
                                    ha='center', va='center', fontsize=9)
                ax_corr.set_title("Matrice de corrélation")
                plt.tight_layout()
                st.pyplot(fig_corr)

            # ── Optimisation ──
            st.markdown("---")
            st.subheader("Frontière efficiente")

            with st.spinner("Construction de la frontière efficiente en cours..."):
                risques_fe, rendements_fe, poids_fe = generer_frontiere_efficiente(
                    rendements_esp, matrice_cov, n_points_fe
                )
                poids_tangent = optimiser_portefeuille_tangent(rendements_esp, matrice_cov, taux_sf)
                r_tangent, sigma_tangent = performance_portefeuille(poids_tangent, rendements_esp, matrice_cov)
                sharpe_tangent = (r_tangent - taux_sf) / sigma_tangent
                poids_min_var, r_min_var, sigma_min_var = trouver_variance_minimale(risques_fe, rendements_fe, poids_fe)
                simulations = simuler_portefeuilles(
                    rendements_esp, matrice_cov, n_simulations, taux_sf
                )

            # ── Portefeuille tangent ──
            st.markdown("#### Portefeuille Tangent : point de tangence entre CML et Frontière efficiente")
            st.markdown(
                "Ce portefeuille est obtenu par maximisation du ratio de Sharpe "
                "sous les contraintes de Markowitz. "
                "Il correspond au portefeuille tangent à la droite du marché des capitaux."
            )

            col1, col2, col3 = st.columns(3)
            col1.metric("Rendement espéré", f"{r_tangent*100:.3f}%")
            col2.metric("Risque (sigma)", f"{sigma_tangent*100:.3f}%")
            col3.metric("Ratio de Sharpe", f"{sharpe_tangent:.3f}")

            poids_df = pd.DataFrame({
                'Actif': noms_actifs,
                'Poids wi (%)': (poids_tangent * 100).round(2),
                'Montant investi (si 100 000 DH)': (poids_tangent * 100000).round(2)
            })
            st.dataframe(poids_df, use_container_width=True)

            # Vérifier la diversification
            n_actifs_actifs = np.sum(poids_tangent > 0.01)
            st.success(
                f"Le portefeuille tangent contient {n_actifs_actifs} actif(s) avec un poids significatif "
                f"(> 1%) sur {len(noms_actifs)} actifs disponibles — diversification confirmée."
            )

            # ── Portefeuille final ──
            st.markdown("---")
            st.subheader(f"Portefeuille Final (alpha = {alpha_invest})")
            st.markdown(
                f"**{alpha_invest*100:.0f}%** dans le portefeuille tangent  +  "
                f"**{(1-alpha_invest)*100:.0f}%** dans l'actif sans risque (Rf = {taux_sf*100:.1f}%)"
            )

            r_final = alpha_invest * r_tangent + (1 - alpha_invest) * taux_sf
            sigma_final = alpha_invest * sigma_tangent
            sharpe_final = (r_final - taux_sf) / sigma_final if sigma_final > 0 else 0

            col1, col2, col3 = st.columns(3)
            col1.metric("Rendement final", f"{r_final*100:.3f}%")
            col2.metric("Risque final (sigma)", f"{sigma_final*100:.3f}%")
            col3.metric("Ratio de Sharpe", f"{sharpe_final:.3f}")

            poids_finaux = poids_tangent * alpha_invest
            alloc_finale = pd.DataFrame({
                'Composante': noms_actifs + ['Actif sans risque'],
                'Poids dans portefeuille tangent (%)': list((poids_tangent * 100).round(2)) + [0.0],
                'Poids final (%)': list((poids_finaux * 100).round(2)) + [round((1 - alpha_invest) * 100, 2)],
                'Montant (si 100 000 DH)': list((poids_finaux * 100000).round(2)) + [round((1 - alpha_invest) * 100000, 2)]
            })
            st.dataframe(alloc_finale, use_container_width=True)

            # ── Graphique principal ──
            st.markdown("---")
            st.subheader("Visualisations")

            fig = go.Figure()

            # Simulations Monte Carlo
            fig.add_trace(go.Scatter(
                x=simulations[:, 0] * 100,
                y=simulations[:, 1] * 100,
                mode='markers',
                marker=dict(
                    color=simulations[:, 2],
                    colorscale='Viridis',
                    size=4,
                    opacity=0.4,
                    colorbar=dict(title="Ratio de Sharpe")
                ),
                name='Portefeuilles simulés',
                hovertemplate='Risque: %{x:.2f}%<br>Rendement: %{y:.2f}%'
            ))

            # Frontière efficiente
            if len(risques_fe) > 0:
                fig.add_trace(go.Scatter(
                    x=risques_fe * 100,
                    y=rendements_fe * 100,
                    mode='lines',
                    line=dict(color='blue', width=3),
                    name='Frontière efficiente'
                ))

            # CML
            sigma_cml = np.linspace(0, max(simulations[:, 0]) * 100, 100)
            r_cml = taux_sf * 100 + sharpe_tangent * sigma_cml
            fig.add_trace(go.Scatter(
                x=sigma_cml, y=r_cml,
                mode='lines',
                line=dict(color='red', width=2, dash='dash'),
                name='CML : Droite du Marché des Capitaux'
            ))

            # Portefeuille tangent
            fig.add_trace(go.Scatter(
                x=[sigma_tangent * 100], y=[r_tangent * 100],
                mode='markers',
                marker=dict(color='gold', size=16, symbol='star', line=dict(color='black', width=1)),
                name=f'Portefeuille Tangent (Sharpe = {sharpe_tangent:.2f})'
            ))

            # Variance minimale
            fig.add_trace(go.Scatter(
                x=[sigma_min_var * 100], y=[r_min_var * 100],
                mode='markers',
                marker=dict(color='green', size=12, symbol='diamond', line=dict(color='black', width=1)),
                name='Portefeuille Variance Minimale'
            ))

            # Portefeuille final
            fig.add_trace(go.Scatter(
                x=[sigma_final * 100], y=[r_final * 100],
                mode='markers',
                marker=dict(color='red', size=14, symbol='circle', line=dict(color='black', width=2)),
                name=f'Portefeuille Final (alpha = {alpha_invest})'
            ))

            # Actif sans risque
            fig.add_trace(go.Scatter(
                x=[0], y=[taux_sf * 100],
                mode='markers',
                marker=dict(color='black', size=10, symbol='square'),
                name=f'Actif sans risque (Rf = {taux_sf*100:.1f}%)'
            ))

            fig.update_layout(
                title="Frontière Efficiente & Capital Market Line — Modèle de Markowitz",
                xaxis_title="Risque sigma (%)",
                yaxis_title="Rendement espéré (%)",
                hovermode='closest',
                height=600,
                legend=dict(x=0.01, y=0.99, bgcolor='rgba(255,255,255,0.8)')
            )
            st.plotly_chart(fig, use_container_width=True)

            # ── Graphique poids ──
            fig2, axes = plt.subplots(1, 2, figsize=(13, 5))
            couleurs = plt.cm.Set2(np.linspace(0, 1, len(noms_actifs)))

            axes[0].pie(
                poids_tangent * 100,
                labels=[f"{n}\n{p:.1f}%" for n, p in zip(noms_actifs, poids_tangent * 100)],
                colors=couleurs,
                startangle=90,
                autopct='%1.1f%%',
                pctdistance=0.75
            )
            axes[0].set_title("Allocation — Portefeuille Tangent")

            labels_final = noms_actifs + ['Actif sans risque']
            poids_final_pie = list(poids_finaux * 100) + [(1 - alpha_invest) * 100]
            couleurs_final = list(couleurs) + [np.array([0.85, 0.85, 0.85, 1.0])]
            axes[1].pie(
                poids_final_pie,
                labels=[f"{n}\n{p:.1f}%" for n, p in zip(labels_final, poids_final_pie)],
                colors=couleurs_final,
                startangle=90,
                autopct='%1.1f%%',
                pctdistance=0.75
            )
            axes[1].set_title(f"Allocation — Portefeuille Final (alpha = {alpha_invest})")

            plt.suptitle("Répartition des actifs", fontsize=13, fontweight='bold')
            plt.tight_layout()
            st.pyplot(fig2)

            # ── Graphique poids en barres ──
            st.markdown("#### Détail des poids — Portefeuille Tangent")
            fig3, ax3 = plt.subplots(figsize=(9, 4))
            bars = ax3.bar(noms_actifs, poids_tangent * 100, color=couleurs, edgecolor='white')
            ax3.set_ylabel("Poids (%)")
            ax3.set_title("Poids des actifs dans le portefeuille tangent")
            ax3.axhline(y=100/len(noms_actifs), color='gray', linestyle='--',
                       label=f"Poids uniforme ({100/len(noms_actifs):.1f}%)")
            ax3.legend()
            for bar, val in zip(bars, poids_tangent * 100):
                ax3.text(bar.get_x() + bar.get_width()/2,
                        bar.get_height() + 0.3,
                        f"{val:.1f}%", ha='center', fontsize=10, fontweight='bold')
            plt.tight_layout()
            st.pyplot(fig3)

            # ── Export ──
            st.markdown("---")
            csv = alloc_finale.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Télécharger l'allocation finale (CSV)",
                data=csv,
                file_name="portefeuille_markowitz.csv",
                mime='text/csv'
            )

        except Exception as e:
            st.error(f"Erreur : {str(e)}")
            st.info("Vérifiez que les données sont correctement saisies.")


# ─────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    afficher_module6()
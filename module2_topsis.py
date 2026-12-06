import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def topsis(matrice, poids, types_criteres):
    """
    Applique la méthode TOPSIS.
    
    Parameters:
    - matrice : np.array (m x n) — m fournisseurs, n critères
    - poids : list de n poids (somme = 1)
    - types_criteres : list de n éléments ('max' ou 'min')
    
    Returns:
    - scores : scores de proximité Ci pour chaque fournisseur
    - distances_pos : distances à la solution idéale positive
    - distances_neg : distances à la solution idéale négative
    - matrice_ponderee : matrice pondérée normalisée
    """
    m, n = matrice.shape

    # Étape 1 — Normalisation
    norms = np.sqrt((matrice ** 2).sum(axis=0))
    matrice_norm = matrice / norms

    # Étape 2 — Pondération
    poids = np.array(poids)
    matrice_ponderee = matrice_norm * poids

    # Étape 3 — Solutions idéales
    solution_pos = []
    solution_neg = []
    for j in range(n):
        if types_criteres[j] == 'max':
            solution_pos.append(matrice_ponderee[:, j].max())
            solution_neg.append(matrice_ponderee[:, j].min())
        else:
            solution_pos.append(matrice_ponderee[:, j].min())
            solution_neg.append(matrice_ponderee[:, j].max())

    solution_pos = np.array(solution_pos)
    solution_neg = np.array(solution_neg)

    # Étape 4 — Distances
    distances_pos = np.sqrt(((matrice_ponderee - solution_pos) ** 2).sum(axis=1))
    distances_neg = np.sqrt(((matrice_ponderee - solution_neg) ** 2).sum(axis=1))

    # Étape 5 — Score de proximité
    scores = distances_neg / (distances_pos + distances_neg)

    return scores, distances_pos, distances_neg, matrice_ponderee, solution_pos, solution_neg


# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module2():
    st.title("Module 2 : Sélection du Meilleur Fournisseur")
    st.markdown("**Méthode : TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution)**")
    st.markdown("---")

    # ── Paramètres ──
    st.subheader("Configuration du problème")

    col1, col2 = st.columns(2)
    with col1:
        n_fournisseurs = st.number_input("Nombre de fournisseurs", min_value=2, max_value=20, value=3)
    with col2:
        n_criteres = st.number_input("Nombre de critères", min_value=2, max_value=10, value=4)

    # ── Noms ──
    st.markdown("####  Noms des fournisseurs")
    noms_fournisseurs = []
    cols_f = st.columns(min(int(n_fournisseurs), 4))
    for i in range(int(n_fournisseurs)):
        nom = cols_f[i % 4].text_input(f"Fournisseur {i+1}", value=f"F{i+1}", key=f"fnom_{i}")
        noms_fournisseurs.append(nom)

    st.markdown("####  Noms et types des critères")
    noms_criteres = []
    types_criteres = []
    poids_criteres = []

    for j in range(int(n_criteres)):
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            nom = st.text_input(f"Critère {j+1}", value=["Prix", "Délai livraison", "Qualité", "Fiabilité"][j] if j < 4 else f"Critère {j+1}", key=f"cnom_{j}")
        with col_b:
            type_c = st.selectbox(f"Type", ["min", "max"], key=f"ctype_{j}")
        with col_c:
            poids = st.number_input(f"Poids", min_value=0.0, max_value=1.0, value=round(1/n_criteres, 2), step=0.01, key=f"cpoids_{j}")
        noms_criteres.append(nom)
        types_criteres.append(type_c)
        poids_criteres.append(poids)

    # Vérification somme des poids
    somme_poids = sum(poids_criteres)
    if abs(somme_poids - 1.0) > 0.01:
        st.warning(f"La somme des poids est {somme_poids:.2f} — elle doit être égale à 1.00. Les poids seront normalisés automatiquement.")
        poids_criteres = [p / somme_poids for p in poids_criteres]

    # ── Source des données ──
    st.markdown("---")
    st.subheader("Source des données")
    source = st.radio("Comment souhaitez-vous saisir les données ?",
                      ["Saisie manuelle", "Importer un fichier CSV/Excel"])

    df = None

    if source == "Saisie manuelle":
        st.markdown("#### Matrice de décision")
        st.info("Remplissez les valeurs de chaque fournisseur pour chaque critère.")

        data_vide = pd.DataFrame(
            np.zeros((int(n_fournisseurs), int(n_criteres))),
            index=noms_fournisseurs,
            columns=noms_criteres
        )
        df_edit = st.data_editor(data_vide, use_container_width=True)
        df = df_edit

    else:
        st.info("Le fichier doit avoir les fournisseurs en lignes et les critères en colonnes.")
        fichier = st.file_uploader("Choisir un fichier CSV ou Excel", type=["csv", "xlsx"])
        if fichier is not None:
            if fichier.name.endswith(".csv"):
                df = pd.read_csv(fichier, index_col=0)
            else:
                df = pd.read_excel(fichier, index_col=0)
            st.success(f"Bravo Fichier chargé : {df.shape[0]} fournisseurs, {df.shape[1]} critères")
            st.dataframe(df, use_container_width=True)
            noms_fournisseurs = list(df.index)
            noms_criteres = list(df.columns)

    # ── Lancement ──
    if df is not None and st.button(" Lancer TOPSIS", type="primary"):
        try:
            matrice = df.values.astype(float)

            scores, d_pos, d_neg, mat_pond, sol_pos, sol_neg = topsis(
                matrice, poids_criteres, types_criteres
            )

            # Classement
            classement = np.argsort(scores)[::-1] + 1
            rangs = np.argsort(np.argsort(scores)[::-1]) + 1

            # ── Résultats ──
            st.markdown("---")
            st.subheader(" Résultats TOPSIS")

            # Tableau résultats
            resultats_df = pd.DataFrame({
                "Fournisseur": noms_fournisseurs,
                "Distance d⁺ (idéal positif)": d_pos.round(4),
                "Distance d⁻ (idéal négatif)": d_neg.round(4),
                "Score Ci": scores.round(4),
                "Rang": rangs
            }).sort_values("Rang")

            st.dataframe(resultats_df, use_container_width=True)

            # Meilleur fournisseur
            meilleur_idx = np.argmax(scores)
            st.success(f"**Meilleur fournisseur : {noms_fournisseurs[meilleur_idx]}** avec un score Ci = {scores[meilleur_idx]:.4f}")

            # ── Graphiques ──
            st.markdown("#### Visualisation des scores")

            fig, axes = plt.subplots(1, 2, figsize=(12, 4))

            # Barres scores
            couleurs = ['gold' if i == meilleur_idx else 'steelblue' for i in range(len(noms_fournisseurs))]
            axes[0].bar(noms_fournisseurs, scores, color=couleurs, edgecolor='white')
            axes[0].set_title("Score de proximité Ci par fournisseur")
            axes[0].set_ylabel("Score Ci")
            axes[0].set_ylim(0, 1)
            for i, v in enumerate(scores):
                axes[0].text(i, v + 0.01, f"{v:.3f}", ha='center', fontweight='bold')

            # Distances
            x = np.arange(len(noms_fournisseurs))
            width = 0.35
            axes[1].bar(x - width/2, d_pos, width, label='d⁺ (idéal positif)', color='tomato')
            axes[1].bar(x + width/2, d_neg, width, label='d⁻ (idéal négatif)', color='mediumseagreen')
            axes[1].set_xticks(x)
            axes[1].set_xticklabels(noms_fournisseurs)
            axes[1].set_title("Distances aux solutions idéales")
            axes[1].legend()

            plt.tight_layout()
            st.pyplot(fig)

            # ── Radar chart ──
            st.markdown("#### Comparaison des fournisseurs (Radar)")
            matrice_norm = matrice / matrice.max(axis=0)

            fig_radar = go.Figure()
            for i, fournisseur in enumerate(noms_fournisseurs):
                valeurs = list(matrice_norm[i]) + [matrice_norm[i][0]]
                categories = noms_criteres + [noms_criteres[0]]
                fig_radar.add_trace(go.Scatterpolar(
                    r=valeurs,
                    theta=categories,
                    fill='toself',
                    name=fournisseur
                ))

            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                showlegend=True,
                title="Comparaison des fournisseurs par critère"
            )
            st.plotly_chart(fig_radar, use_container_width=True)

            # ── Détails calcul ──
            with st.expander(" Détails des calculs (pour le rapport)"):
                st.markdown("**Matrice pondérée normalisée :**")
                mp_df = pd.DataFrame(mat_pond.round(4), index=noms_fournisseurs, columns=noms_criteres)
                st.dataframe(mp_df, use_container_width=True)

                st.markdown("**Solution idéale positive A⁺ :**")
                st.dataframe(pd.DataFrame([sol_pos.round(4)], columns=noms_criteres), use_container_width=True)

                st.markdown("**Solution idéale négative A⁻ :**")
                st.dataframe(pd.DataFrame([sol_neg.round(4)], columns=noms_criteres), use_container_width=True)

        except Exception as e:
            st.error(f" Erreur : {str(e)}")
            st.info("Vérifiez que toutes les valeurs sont numériques et correctement saisies.")


# ─────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    afficher_module2()
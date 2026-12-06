import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from scipy.optimize import linprog

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def resoudre_simplex(profits, contraintes_A, contraintes_b, noms_produits, noms_ressources):
    """
    Résout le problème de maximisation du profit par programmation linéaire.
    Utilise scipy.optimize.linprog (minimisation de -Z).

    Parameters:
    - profits          : list des profits unitaires [p1, p2, ..., pn]
    - contraintes_A    : matrice des contraintes (m x n)
    - contraintes_b    : vecteur des disponibilités [b1, b2, ..., bm]
    - noms_produits    : noms des produits
    - noms_ressources  : noms des ressources

    Returns:
    - resultat : objet OptimizeResult de scipy
    - quantites_opt : quantités optimales à produire
    - profit_max : profit maximum
    """
    # linprog minimise, donc on minimise -Z pour maximiser Z
    c = [-p for p in profits]

    # Contraintes : A_ub @ x <= b_ub
    A_ub = contraintes_A
    b_ub = contraintes_b

    # Bornes : xi >= 0
    bounds = [(0, None) for _ in profits]

    resultat = linprog(
        c,
        A_ub=A_ub,
        b_ub=b_ub,
        bounds=bounds,
        method='highs'
    )

    if resultat.success:
        quantites_opt = resultat.x
        profit_max = -resultat.fun
        return resultat, quantites_opt, profit_max
    else:
        return resultat, None, None


def calculer_tableau_simplex_manuel(profits, A, b):
    """
    Effectue les itérations du Simplex manuellement pour afficher le tableau.
    Returns l'historique des tableaux.
    """
    m, n = A.shape
    historique = []

    # Mise sous forme standard avec variables d'écart
    tableau = np.zeros((m + 1, n + m + 1))
    tableau[:m, :n] = A
    tableau[:m, n:n+m] = np.eye(m)
    tableau[:m, -1] = b
    tableau[m, :n] = [-p for p in profits]

    base = list(range(n, n + m))
    noms_vars = [f"q{j+1}" for j in range(n)] + [f"e{i+1}" for i in range(m)]

    historique.append({
        'tableau': tableau.copy(),
        'base': base.copy(),
        'noms_vars': noms_vars.copy(),
        'iteration': 0,
        'description': 'Tableau initial'
    })

    max_iter = 50
    for iteration in range(1, max_iter + 1):
        # Ligne Z (dernière ligne)
        ligne_z = tableau[m, :-1]

        # Test optimalité
        if all(v >= -1e-10 for v in ligne_z):
            break

        # Variable entrante : colonne avec valeur la plus négative dans Z
        col_pivot = int(np.argmin(ligne_z))

        # Variable sortante : ratio minimum
        ratios = []
        for i in range(m):
            if tableau[i, col_pivot] > 1e-10:
                ratios.append(tableau[i, -1] / tableau[i, col_pivot])
            else:
                ratios.append(float('inf'))

        if all(r == float('inf') for r in ratios):
            break

        ligne_pivot = int(np.argmin(ratios))

        # Pivot
        pivot = tableau[ligne_pivot, col_pivot]
        tableau[ligne_pivot] = tableau[ligne_pivot] / pivot

        for i in range(m + 1):
            if i != ligne_pivot:
                tableau[i] = tableau[i] - tableau[i, col_pivot] * tableau[ligne_pivot]

        base[ligne_pivot] = col_pivot

        historique.append({
            'tableau': tableau.copy(),
            'base': base.copy(),
            'noms_vars': noms_vars.copy(),
            'iteration': iteration,
            'description': f'Itération {iteration} — Variable entrante: {noms_vars[col_pivot]}, Sortante: {noms_vars[base[ligne_pivot]] if iteration > 1 else "—"}'
        })

    return historique, tableau, base, noms_vars


def analyser_sensibilite(profits, A, b, quantites_opt):
    """Analyse de sensibilité basique sur les profits."""
    variations = []
    for i, (p, q) in enumerate(zip(profits, quantites_opt)):
        variations.append({
            'Produit': f'Produit {i+1}',
            'Profit unitaire actuel': p,
            'Quantité optimale': round(q, 2),
            'Contribution au profit': round(p * q, 2)
        })
    return pd.DataFrame(variations)


# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module5():
    st.title(" Module 5 : Optimisation du Profit de Production")
    st.markdown("**Méthode : Programmation Linéaire & Algorithme Simplex**")
    st.markdown("---")

    # ── Explication ──
    with st.expander(" Formulation du problème"):
        st.markdown("""
        **Fonction objectif :**
        $$\\max \\ Z = \\sum_{j=1}^{n} p_j \\cdot q_j$$
        
        **Contraintes de ressources :**
        $$\\sum_{j=1}^{n} a_{ij} \\cdot q_j \\leq b_i \\quad \\forall i$$
        
        **Non-négativité :**
        $$q_j \\geq 0 \\quad \\forall j$$
        
        Où $p_j$ = profit unitaire du produit $j$, $q_j$ = quantité à produire,
        $a_{ij}$ = quantité de ressource $i$ pour produire une unité de $j$,
        $b_i$ = disponibilité de la ressource $i$.
        """)

    # ── Configuration ──
    st.subheader("Configuration du problème")
    col1, col2 = st.columns(2)
    with col1:
        n_produits = st.number_input("Nombre de produits", min_value=1, max_value=10, value=2)
    with col2:
        n_ressources = st.number_input("Nombre de ressources", min_value=1, max_value=10, value=2)

    # ── Noms produits ──
    st.markdown("####  Noms des produits et profits unitaires")
    noms_produits = []
    profits = []
    cols_p = st.columns(min(int(n_produits), 4))
    for j in range(int(n_produits)):
        with cols_p[j % 4]:
            nom = st.text_input(f"Produit {j+1}", value=f"P{j+1}", key=f"pnom_{j}")
            profit = st.number_input(f"Profit (DH)", min_value=0.0, value=50.0 + j*10, key=f"profit_{j}")
            noms_produits.append(nom)
            profits.append(profit)

    # ── Noms ressources ──
    st.markdown("####  Noms des ressources")
    noms_ressources = []
    cols_r = st.columns(min(int(n_ressources), 4))
    for i in range(int(n_ressources)):
        with cols_r[i % 4]:
            nom = st.text_input(f"Ressource {i+1}",
                               value=["Matières premières (kg)", "Heures de travail (h)"][i] if i < 2 else f"Ressource {i+1}",
                               key=f"rnom_{i}")
            noms_ressources.append(nom)

    # ── Source des données ──
    st.markdown("---")
    st.subheader(" Matrice des contraintes")
    source = st.radio("Comment souhaitez-vous saisir les données ?",
                      ["Saisie manuelle", "Importer un fichier CSV/Excel"])

    A = None
    b = None

    if source == "Saisie manuelle":
        st.markdown("####  Coefficients des contraintes $a_{ij}$")
        st.info("Entrez la quantité de chaque ressource nécessaire pour produire une unité de chaque produit.")

        data_A = pd.DataFrame(
            np.ones((int(n_ressources), int(n_produits))),
            index=noms_ressources,
            columns=noms_produits
        )
        df_A = st.data_editor(data_A, use_container_width=True)
        A = df_A.values.astype(float)

        st.markdown("#### Disponibilités des ressources $b_i$")
        b = []
        cols_b = st.columns(min(int(n_ressources), 4))
        for i in range(int(n_ressources)):
            val = cols_b[i % 4].number_input(
                f"{noms_ressources[i]}",
                min_value=0.0, value=120.0 + i*40,
                key=f"dispo_{i}"
            )
            b.append(val)

    else:
        st.info("""Le fichier Excel doit contenir :
        - Feuille 1 : Matrice A (ressources en lignes, produits en colonnes)
        - Feuille 2 : Disponibilités b (une colonne 'Disponibilite')
        - Feuille 3 : Profits (une colonne 'Profit')""")
        fichier = st.file_uploader("Choisir un fichier Excel", type=["xlsx"])
        if fichier is not None:
            df_A = pd.read_excel(fichier, sheet_name=0, index_col=0)
            df_b = pd.read_excel(fichier, sheet_name=1)
            df_profits = pd.read_excel(fichier, sheet_name=2)
            A = df_A.values.astype(float)
            b = df_b.iloc[:, 0].values.tolist()
            profits = df_profits.iloc[:, 0].values.tolist()
            noms_ressources = list(df_A.index)
            noms_produits = list(df_A.columns)
            st.success("Bravo Fichier chargé avec succès")
            st.dataframe(df_A, use_container_width=True)

    # ── Lancement ──
    if A is not None and b is not None:
        afficher_tableau_simplex = st.checkbox("Afficher les tableaux Simplex itératifs", value=True)

        if st.button(" Lancer l'optimisation Simplex", type="primary"):
            try:
                resultat, quantites_opt, profit_max = resoudre_simplex(
                    profits, A, b, noms_produits, noms_ressources
                )

                if resultat.success:
                    # ── Résultats ──
                    st.markdown("---")
                    st.subheader(" Résultats optimaux")

                    col1, col2, col3 = st.columns(3)
                    col1.metric(" Profit maximum Z*", f"{profit_max:,.2f} DH")
                    col2.metric(" Statut", "Optimal")
                    col3.metric(" Itérations", f"{resultat.message}")

                    # Quantités optimales
                    st.markdown("####  Quantités optimales à produire")
                    quant_df = pd.DataFrame({
                        'Produit': noms_produits,
                        'Quantité optimale (unités)': [round(q, 2) for q in quantites_opt],
                        'Profit unitaire (DH)': profits,
                        'Contribution au profit (DH)': [round(p * q, 2) for p, q in zip(profits, quantites_opt)]
                    })
                    st.dataframe(quant_df, use_container_width=True)

                    # Formule Z*
                    formule_z = " + ".join([f"{p}×{round(q, 2)}" for p, q in zip(profits, quantites_opt)])
                    st.markdown(f"**Z* = {formule_z} = {profit_max:,.2f} DH**")

                    # Utilisation des ressources
                    st.markdown("#### Utilisation des ressources")
                    utilisation = A @ quantites_opt
                    ressources_df = pd.DataFrame({
                        'Ressource': noms_ressources,
                        'Disponibilité': b,
                        'Utilisée': [round(u, 2) for u in utilisation],
                        'Restante (écart)': [round(bi - u, 2) for bi, u in zip(b, utilisation)],
                        'Taux utilisation (%)': [round(u/bi*100, 1) if bi > 0 else 0 for bi, u in zip(b, utilisation)]
                    })
                    st.dataframe(ressources_df, use_container_width=True)

                    # Alertes ressources
                    for _, row in ressources_df.iterrows():
                        if row['Taux utilisation (%)'] == 100:
                            st.warning(f"**{row['Ressource']}** est un **goulot d'étranglement** (100% utilisée)")
                        elif row['Taux utilisation (%)'] < 50:
                            st.info(f" **{row['Ressource']}** est sous-utilisée ({row['Taux utilisation (%)']}%)")

                    # ── Graphiques ──
                    st.markdown("####  Visualisations")

                    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

                    # Graphique 1 — Quantités optimales
                    couleurs = plt.cm.Set2(np.linspace(0, 1, len(noms_produits)))
                    bars = axes[0].bar(noms_produits, quantites_opt, color=couleurs, edgecolor='white')
                    axes[0].set_title("Quantités optimales à produire")
                    axes[0].set_ylabel("Unités")
                    for bar, val in zip(bars, quantites_opt):
                        axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                                    f"{val:.1f}", ha='center', fontweight='bold')

                    # Graphique 2 — Contribution au profit
                    contributions = [p * q for p, q in zip(profits, quantites_opt)]
                    axes[1].pie(contributions, labels=noms_produits, autopct='%1.1f%%',
                               colors=couleurs, startangle=90)
                    axes[1].set_title(f"Contribution au profit\nZ* = {profit_max:,.2f} DH")

                    # Graphique 3 — Utilisation des ressources
                    x = range(len(noms_ressources))
                    width = 0.35
                    axes[2].bar([i - width/2 for i in x], b, width,
                               label='Disponible', color='steelblue', alpha=0.7)
                    axes[2].bar([i + width/2 for i in x], utilisation, width,
                               label='Utilisée', color='tomato', alpha=0.7)
                    axes[2].set_xticks(x)
                    axes[2].set_xticklabels(noms_ressources, rotation=15, ha='right')
                    axes[2].set_title("Utilisation des ressources")
                    axes[2].set_ylabel("Quantité")
                    axes[2].legend()

                    plt.tight_layout()
                    st.pyplot(fig)

                    # ── Région réalisable (2 produits seulement) ──
                    if len(noms_produits) == 2:
                        st.markdown("#### Région réalisable et point optimal")
                        fig2, ax = plt.subplots(figsize=(8, 6))

                        q1_max = max(b[i] / A[i, 0] for i in range(len(b)) if A[i, 0] > 0) * 1.2
                        q2_max = max(b[i] / A[i, 1] for i in range(len(b)) if A[i, 1] > 0) * 1.2
                        q1 = np.linspace(0, q1_max, 400)

                        for i, (nom_r, ai, bi) in enumerate(zip(noms_ressources, A, b)):
                            if A[i, 1] > 0:
                                q2_contrainte = (bi - A[i, 0] * q1) / A[i, 1]
                                ax.plot(q1, q2_contrainte, label=f"{nom_r} ≤ {bi}", linewidth=2)

                        # Région réalisable
                        from matplotlib.patches import Polygon
                        from matplotlib.collections import PatchCollection

                        ax.fill_between(q1, 0,
                                       np.minimum.reduce([(b[i] - A[i, 0]*q1)/A[i, 1]
                                                          for i in range(len(b)) if A[i, 1] > 0]),
                                       where=q1 >= 0, alpha=0.2, color='steelblue', label='Région réalisable')

                        # Point optimal
                        ax.plot(quantites_opt[0], quantites_opt[1], 'r*', markersize=15,
                               label=f'Optimal ({quantites_opt[0]:.1f}, {quantites_opt[1]:.1f})')

                        ax.set_xlim(0, q1_max)
                        ax.set_ylim(0, q2_max)
                        ax.set_xlabel(f"Quantité {noms_produits[0]}")
                        ax.set_ylabel(f"Quantité {noms_produits[1]}")
                        ax.set_title("Région réalisable et solution optimale")
                        ax.legend()
                        ax.grid(True, alpha=0.3)
                        plt.tight_layout()
                        st.pyplot(fig2)

                    # ── Tableau Simplex ──
                    if afficher_tableau_simplex:
                        st.markdown("---")
                        st.subheader(" Tableaux Simplex itératifs")
                        historique, _, base_finale, noms_vars = calculer_tableau_simplex_manuel(
                            profits, A, np.array(b)
                        )

                        for etape in historique:
                            st.markdown(f"**{etape['description']}**")
                            n_p = int(n_produits)
                            n_r = int(n_ressources)
                            cols_tab = noms_vars + ['b']
                            tab_df = pd.DataFrame(
                                etape['tableau'].round(3),
                                columns=cols_tab,
                                index=[f"R{i+1}" for i in range(n_r)] + ['Z']
                            )
                            st.dataframe(tab_df, use_container_width=True)

                    # ── Analyse de sensibilité ──
                    st.markdown("---")
                    st.subheader(" Analyse de sensibilité")
                    df_sens = analyser_sensibilite(profits, A, b, quantites_opt)
                    st.dataframe(df_sens, use_container_width=True)

                    # ── Export ──
                    st.markdown("---")
                    csv = quant_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label=" Télécharger les résultats (CSV)",
                        data=csv,
                        file_name="resultats_simplex.csv",
                        mime='text/csv'
                    )

                else:
                    st.error(f" Pas de solution optimale : {resultat.message}")
                    st.info("Vérifiez que les contraintes ne sont pas contradictoires.")

            except Exception as e:
                st.error(f" Erreur : {str(e)}")
                st.info("Vérifiez que toutes les données sont correctement saisies.")


# ─────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    afficher_module5()
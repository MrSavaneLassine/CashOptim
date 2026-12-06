import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def solution_initiale_moindre_cout(couts, offres, demandes):
    """Calcule la solution initiale par la méthode du moindre coût."""
    m, n = couts.shape
    allocation = np.zeros((m, n))
    offres_rest = offres.copy().astype(float)
    demandes_rest = demandes.copy().astype(float)
    couts_temp = couts.copy().astype(float)

    while offres_rest.sum() > 0 and demandes_rest.sum() > 0:
        # Trouver la case de coût minimum
        idx = np.unravel_index(np.argmin(couts_temp), couts_temp.shape)
        i, j = idx

        quantite = min(offres_rest[i], demandes_rest[j])
        allocation[i][j] = quantite
        offres_rest[i] -= quantite
        demandes_rest[j] -= quantite

        if offres_rest[i] == 0:
            couts_temp[i, :] = np.inf
        if demandes_rest[j] == 0:
            couts_temp[:, j] = np.inf

    return allocation


def calculer_cout_total(couts, allocation):
    """Calcule le coût total d'une allocation."""
    return (couts * allocation).sum()


def calculer_potentiels(couts, allocation):
    """Calcule les potentiels u_i et v_j par la méthode MODI."""
    m, n = couts.shape
    u = [None] * m
    v = [None] * n
    u[0] = 0

    cases_base = [(i, j) for i in range(m) for j in range(n) if allocation[i][j] > 0]

    # Itérations pour calculer tous les potentiels
    max_iter = (m + n) * 10
    iter_count = 0
    while None in u or None in v:
        iter_count += 1
        if iter_count > max_iter:
            break
        for (i, j) in cases_base:
            if u[i] is not None and v[j] is None:
                v[j] = couts[i][j] - u[i]
            elif v[j] is not None and u[i] is None:
                u[i] = couts[i][j] - v[j]

    return u, v


def calculer_couts_reduits(couts, allocation, u, v):
    """Calcule les coûts réduits delta_ij pour les cases hors base."""
    m, n = couts.shape
    delta = np.full((m, n), np.nan)
    for i in range(m):
        for j in range(n):
            if allocation[i][j] == 0 and u[i] is not None and v[j] is not None:
                delta[i][j] = couts[i][j] - u[i] - v[j]
    return delta


def trouver_cycle(allocation, entree_i, entree_j):
    """Trouve le cycle fermé pour la case entrante."""
    m, n = allocation.shape
    cases_base = [(i, j) for i in range(m) for j in range(n) if allocation[i][j] > 0]
    cases_base.append((entree_i, entree_j))

    def chercher_cycle(chemin):
        i, j = chemin[-1]
        if len(chemin) > 3 and chemin[-1] == chemin[0]:
            return chemin
        direction = 'col' if len(chemin) % 2 == 1 else 'ligne'
        if direction == 'ligne':
            candidats = [(i, jj) for (ii, jj) in cases_base if ii == i and jj != j]
        else:
            candidats = [(ii, j) for (ii, jj) in cases_base if jj == j and ii != i]

        for candidat in candidats:
            if candidat not in chemin[1:]:
                result = chercher_cycle(chemin + [candidat])
                if result:
                    return result
        return None

    cycle = chercher_cycle([(entree_i, entree_j)])
    return cycle


def optimiser_modi(couts, offres, demandes):
    """
    Résout le problème de transport par l'algorithme MODI.
    Retourne l'allocation optimale et l'historique des itérations.
    """
    # Équilibrage
    total_offre = sum(offres)
    total_demande = sum(demandes)
    couts = couts.copy().astype(float)
    offres = list(offres)
    demandes = list(demandes)

    if total_offre > total_demande:
        couts = np.hstack([couts, np.zeros((len(offres), 1))])
        demandes.append(total_offre - total_demande)
    elif total_demande > total_offre:
        couts = np.vstack([couts, np.zeros((1, len(demandes)))])
        offres.append(total_demande - total_offre)

    offres = np.array(offres, dtype=float)
    demandes = np.array(demandes, dtype=float)

    allocation = solution_initiale_moindre_cout(couts, offres, demandes)
    historique = []
    cout_initial = calculer_cout_total(couts, allocation)
    historique.append(("Solution initiale (Moindre Coût)", allocation.copy(), cout_initial))

    max_iter = 100
    for iteration in range(max_iter):
        u, v = calculer_potentiels(couts, allocation)
        delta = calculer_couts_reduits(couts, allocation, u, v)

        # Vérifier optimalité
        delta_valides = delta[~np.isnan(delta)]
        if len(delta_valides) == 0 or delta_valides.min() >= -1e-10:
            break

        # Case entrante
        min_idx = np.unravel_index(np.nanargmin(delta), delta.shape)
        entree_i, entree_j = min_idx

        # Trouver cycle
        cycle = trouver_cycle(allocation, entree_i, entree_j)
        if cycle is None:
            break

        # Theta
        cases_moins = [cycle[k] for k in range(1, len(cycle)-1, 2)]
        theta = min(allocation[i][j] for (i, j) in cases_moins)

        # Mise à jour
        for k, (i, j) in enumerate(cycle[:-1]):
            if k % 2 == 0:
                allocation[i][j] += theta
            else:
                allocation[i][j] -= theta

        cout_iter = calculer_cout_total(couts, allocation)
        historique.append((f"Itération {iteration+1}", allocation.copy(), cout_iter))

    return allocation, historique, couts, offres, demandes


# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module3():
    st.title("Module 3 : Optimisation du Transport")
    st.markdown("**Méthode : Algorithme de Modi (MODI)**")
    st.markdown("---")

    # ── Configuration ──
    st.subheader("Configuration du problème")
    col1, col2 = st.columns(2)
    with col1:
        n_entrepots = st.number_input("Nombre d'entrepôts (sources)", min_value=2, max_value=10, value=2)
    with col2:
        n_distributeurs = st.number_input("Nombre de distributeurs (destinations)", min_value=2, max_value=10, value=3)

    # ── Noms ──
    st.markdown("#### Noms des entrepôts et distributeurs")
    col_e, col_d = st.columns(2)

    noms_entrepots = []
    with col_e:
        for i in range(int(n_entrepots)):
            nom = st.text_input(f"Entrepôt {i+1}", value=f"E{i+1}", key=f"enom_{i}")
            noms_entrepots.append(nom)

    noms_distributeurs = []
    with col_d:
        for j in range(int(n_distributeurs)):
            nom = st.text_input(f"Distributeur {j+1}", value=f"D{j+1}", key=f"dnom_{j}")
            noms_distributeurs.append(nom)

    # ── Source des données ──
    st.markdown("---")
    st.subheader(" Source des données")
    source = st.radio("Comment souhaitez-vous saisir les données ?",
                      ["Saisie manuelle", "Importer un fichier CSV/Excel"])

    couts = None
    offres = None
    demandes = None

    if source == "Saisie manuelle":
        st.markdown("####  Matrice des coûts unitaires de transport")
        data_couts = pd.DataFrame(
            np.ones((int(n_entrepots), int(n_distributeurs))),
            index=noms_entrepots,
            columns=noms_distributeurs
        )
        df_couts = st.data_editor(data_couts, use_container_width=True)
        couts = df_couts.values.astype(float)

        st.markdown("####  Offres des entrepôts et Demandes des distributeurs")
        col_offre, col_demande = st.columns(2)

        offres = []
        with col_offre:
            st.markdown("**Offres (capacités entrepôts)**")
            for i in range(int(n_entrepots)):
                val = st.number_input(f"{noms_entrepots[i]}", min_value=0, value=100, key=f"offre_{i}")
                offres.append(val)

        demandes = []
        with col_demande:
            st.markdown("**Demandes (besoins distributeurs)**")
            for j in range(int(n_distributeurs)):
                val = st.number_input(f"{noms_distributeurs[j]}", min_value=0, value=60, key=f"demande_{j}")
                demandes.append(val)

    else:
        st.info("""Le fichier Excel doit contenir :
        - Feuille 1 : Matrice des coûts (entrepôts en lignes, distributeurs en colonnes)
        - Feuille 2 : Offres (une colonne 'Offre')
        - Feuille 3 : Demandes (une colonne 'Demande')""")
        fichier = st.file_uploader("Choisir un fichier Excel", type=["xlsx"])
        if fichier is not None:
            df_couts = pd.read_excel(fichier, sheet_name=0, index_col=0)
            df_offres = pd.read_excel(fichier, sheet_name=1)
            df_demandes = pd.read_excel(fichier, sheet_name=2)
            couts = df_couts.values.astype(float)
            offres = df_offres.iloc[:, 0].values.tolist()
            demandes = df_demandes.iloc[:, 0].values.tolist()
            noms_entrepots = list(df_couts.index)
            noms_distributeurs = list(df_couts.columns)
            st.success("Bravo Fichier chargé avec succès")
            st.markdown("**Matrice des coûts :**")
            st.dataframe(df_couts, use_container_width=True)

    # ── Vérification équilibre ──
    if offres and demandes:
        total_offre = sum(offres)
        total_demande = sum(demandes)
        col_v1, col_v2 = st.columns(2)
        col_v1.metric("Total Offres", f"{total_offre}")
        col_v2.metric("Total Demandes", f"{total_demande}")
        if total_offre != total_demande:
            st.warning(" Problème déséquilibré — une source/destination fictive sera ajoutée automatiquement.")
        else:
            st.success(" Problème équilibré")

    # ── Lancement ──
    if couts is not None and offres and demandes:
        if st.button("Lancer l'algorithme de Modi", type="primary"):
            try:
                allocation, historique, couts_eq, offres_eq, demandes_eq = optimiser_modi(
                    couts, offres, demandes
                )

                cout_optimal = calculer_cout_total(couts_eq, allocation)

                # ── Résultats ──
                st.markdown("---")
                st.subheader(" Résultats")

                col1, col2 = st.columns(2)
                col1.metric(" Coût total optimal Z*", f"{cout_optimal:,.2f} DH")
                col2.metric(" Nombre d'itérations", f"{len(historique) - 1}")

                # Plan de transport optimal
                st.markdown("####  Plan de transport optimal")
                m_eq, n_eq = allocation.shape
                noms_e = noms_entrepots + (["Fictif"] if m_eq > len(noms_entrepots) else [])
                noms_d = noms_distributeurs + (["Fictif"] if n_eq > len(noms_distributeurs) else [])

                alloc_df = pd.DataFrame(
                    allocation.astype(int),
                    index=noms_e,
                    columns=noms_d
                )
                alloc_df["Offre"] = offres_eq.astype(int)
                demandes_row = list(demandes_eq.astype(int)) + [int(sum(offres_eq))]
                alloc_df.loc["Demande"] = demandes_row
                st.dataframe(alloc_df, use_container_width=True)

                # Détail des flux
                st.markdown("####  Détail des flux de transport")
                flux_data = []
                for i in range(len(noms_e) - (1 if m_eq > len(noms_entrepots) else 0)):
                    for j in range(len(noms_d) - (1 if n_eq > len(noms_distributeurs) else 0)):
                        if allocation[i][j] > 0:
                            flux_data.append({
                                "De": noms_entrepots[i],
                                "Vers": noms_distributeurs[j],
                                "Quantité": int(allocation[i][j]),
                                "Coût unitaire": couts[i][j],
                                "Coût total": int(allocation[i][j]) * couts[i][j]
                            })
                flux_df = pd.DataFrame(flux_data)
                if not flux_df.empty:
                    st.dataframe(flux_df, use_container_width=True)

                # ── Graphique évolution du coût ──
                st.markdown("####  Évolution du coût total")
                couts_iter = [h[2] for h in historique]
                labels_iter = [h[0] for h in historique]

                fig, ax = plt.subplots(figsize=(10, 4))
                ax.plot(range(len(couts_iter)), couts_iter, 'o-', color='steelblue', linewidth=2, markersize=8)
                ax.fill_between(range(len(couts_iter)), couts_iter, alpha=0.2, color='steelblue')
                ax.set_xticks(range(len(labels_iter)))
                ax.set_xticklabels(labels_iter, rotation=15, ha='right')
                ax.set_ylabel("Coût total (DH)")
                ax.set_title("Convergence de l'algorithme de Modi")
                ax.axhline(y=cout_optimal, color='red', linestyle='--', label=f"Z* = {cout_optimal:,.2f}")
                ax.legend()
                plt.tight_layout()
                st.pyplot(fig)

                # ── Visualisation flux ──
                st.markdown("####  Visualisation des flux")
                if not flux_df.empty:
                    fig2, ax2 = plt.subplots(figsize=(10, 5))
                    n_e = len(noms_entrepots)
                    n_d = len(noms_distributeurs)

                    pos_e = {noms_entrepots[i]: (0, i) for i in range(n_e)}
                    pos_d = {noms_distributeurs[j]: (2, j) for j in range(n_d)}

                    for nom, pos in pos_e.items():
                        ax2.plot(*pos, 'o', color='steelblue', markersize=20)
                        ax2.text(pos[0] - 0.1, pos[1], nom, ha='right', va='center', fontsize=10)

                    for nom, pos in pos_d.items():
                        ax2.plot(*pos, 's', color='mediumseagreen', markersize=20)
                        ax2.text(pos[0] + 0.1, pos[1], nom, ha='left', va='center', fontsize=10)

                    for _, row in flux_df.iterrows():
                        x_e, y_e = pos_e[row["De"]]
                        x_d, y_d = pos_d[row["Vers"]]
                        ax2.annotate("", xy=(x_d, y_d), xytext=(x_e, y_e),
                                     arrowprops=dict(arrowstyle="->", color='gray', lw=1.5))
                        ax2.text(1, (y_e + y_d) / 2, f"{int(row['Quantité'])}",
                                 ha='center', va='center',
                                 bbox=dict(boxstyle='round,pad=0.2', facecolor='lightyellow'))

                    ax2.set_xlim(-0.5, 2.5)
                    ax2.set_title("Flux de transport optimaux")
                    ax2.axis('off')
                    plt.tight_layout()
                    st.pyplot(fig2)

                # ── Historique ──
                with st.expander(" Historique des itérations (pour le rapport)"):
                    for nom_iter, alloc_iter, cout_iter in historique:
                        st.markdown(f"**{nom_iter} — Coût : {cout_iter:,.2f} DH**")
                        alloc_iter_df = pd.DataFrame(
                            alloc_iter[:len(noms_entrepots), :len(noms_distributeurs)].astype(int),
                            index=noms_entrepots,
                            columns=noms_distributeurs
                        )
                        st.dataframe(alloc_iter_df, use_container_width=True)

            except Exception as e:
                st.error(f" Erreur : {str(e)}")
                st.info("Vérifiez que les données sont correctement saisies.")


# ─────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    afficher_module3()
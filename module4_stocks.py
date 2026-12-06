import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go

# ─────────────────────────────────────────────
#  FONCTIONS ALGORITHMIQUES
# ─────────────────────────────────────────────

def calculer_indicateurs_stock(s_initial, s_final, jours=30):
    """
    Calcule les indicateurs de stock pour un mois donné.
    
    Parameters:
    - s_initial : stock au début du mois
    - s_final   : stock à la fin du mois
    - jours     : nombre de jours du mois (défaut 30)
    
    Returns:
    - q_vendue      : quantité vendue durant le mois
    - s_moyen       : stock moyen du mois
    - taux_rotation : taux de rotation du stock
    - duree_moyenne : durée moyenne du stock en jours
    """
    q_vendue = s_initial - s_final
    s_moyen = (s_initial + s_final) / 2

    if s_moyen == 0:
        return q_vendue, s_moyen, 0, float('inf')

    taux_rotation = q_vendue / s_moyen
    
    if taux_rotation == 0:
        duree_moyenne = float('inf')
    else:
        duree_moyenne = jours / taux_rotation

    return q_vendue, s_moyen, taux_rotation, duree_moyenne


def analyser_stocks_mensuels(df_stocks):
    """
    Analyse les stocks sur plusieurs mois.
    
    Parameters:
    - df_stocks : DataFrame avec colonnes [Mois, Stock_Initial, Stock_Final]
    
    Returns:
    - df_resultats : DataFrame avec tous les indicateurs calculés
    """
    resultats = []
    for i, row in df_stocks.iterrows():
        q_vendue, s_moyen, tr, dm = calculer_indicateurs_stock(
            row['Stock_Initial'], row['Stock_Final']
        )
        
        # Anticipation mois suivant
        if tr > 0:
            duree_anticipee = 30 / tr
        else:
            duree_anticipee = float('inf')

        # Statut du stock
        if dm < 15:
            statut = "insuffisant"
            couleur = "red"
        elif dm <= 25:
            statut = "optimal"
            couleur = "green"
        else:
            statut = "excessif"
            couleur = "orange"

        resultats.append({
            'Mois': row['Mois'],
            'Stock Initial': int(row['Stock_Initial']),
            'Stock Final': int(row['Stock_Final']),
            'Qté Vendue': int(q_vendue),
            'Stock Moyen': round(s_moyen, 1),
            'Taux de Rotation': round(tr, 3),
            'Durée Moyenne (j)': round(dm, 1) if dm != float('inf') else '∞',
            'Statut': statut
        })

    return pd.DataFrame(resultats)


def generer_recommandations(df_resultats):
    """Génère des recommandations basées sur l'analyse des stocks."""
    recommandations = []
    for _, row in df_resultats.iterrows():
        mois = row['Mois']
        statut = row['Statut']
        dm = row['Durée Moyenne (j)']
        tr = row['Taux de Rotation']

        if 'insuffisant' in statut:
            recommandations.append({
                'Mois': mois,
                'Recommandation': f"Commander rapidement — stock ne durera que {dm} jours",
                'Action': 'Réapprovisionner'
            })
        elif 'excessif' in statut:
            recommandations.append({
                'Mois': mois,
                'Recommandation': f"Réduire les commandes — stock dure {dm} jours (liquidités immobilisées)",
                'Action': 'Réduire commandes'
            })
        else:
            recommandations.append({
                'Mois': mois,
                'Recommandation': f"Niveau optimal maintenu — taux de rotation : {tr}",
                'Action': 'Maintenir'
            })
    return pd.DataFrame(recommandations)


# ─────────────────────────────────────────────
#  INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def afficher_module4():
    st.title(" Module 4 : Gestion des Stocks")
    st.markdown("**Méthode : Taux de Rotation & Durée Moyenne de Stock**")
    st.markdown("---")

    # ── Explication ──
    with st.expander("️ Formules utilisées"):
        st.markdown("""
        **Quantité vendue :**
        $$Q_{vendue} = S_{initial} - S_{final}$$
        
        **Stock moyen :**
        $$S_{moyen} = \\frac{S_{initial} + S_{final}}{2}$$
        
        **Taux de rotation :**
        $$T_R = \\frac{Q_{vendue}}{S_{moyen}}$$
        
        **Durée moyenne de stock :**
        $$D_{moyenne} = \\frac{30}{T_R}$$
        
        **Interprétation :**
        - $D < 15$ jours → insuffisant → Commander rapidement
        - $15 \\leq D \\leq 25$ jours → optimal → Maintenir
        - $D > 25$ jours → excessif → Réduire les commandes
        """)

    # ── Configuration ──
    st.subheader("Configuration")
    col1, col2 = st.columns(2)
    with col1:
        n_mois = st.number_input("Nombre de mois à analyser", min_value=2, max_value=24, value=6)
    with col2:
        nom_produit = st.text_input("Nom du produit", value="Produit A")

    # ── Source des données ──
    st.markdown("---")
    st.subheader(" Source des données")
    source = st.radio("Comment souhaitez-vous saisir les données ?",
                      ["Saisie manuelle", "Importer un fichier CSV/Excel"])

    df_stocks = None
    mois_labels = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
                   "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]

    if source == "Saisie manuelle":
        st.markdown("#### ️ Saisie des stocks mensuels")
        st.info("Entrez le stock initial et final pour chaque mois.")

        data_vide = pd.DataFrame({
            'Mois': mois_labels[:int(n_mois)],
            'Stock_Initial': [800] * int(n_mois),
            'Stock_Final': [200] * int(n_mois)
        })
        df_edit = st.data_editor(data_vide, num_rows="fixed", use_container_width=True)
        df_stocks = df_edit

    else:
        st.info("Le fichier doit contenir les colonnes : **Mois**, **Stock_Initial**, **Stock_Final**")
        fichier = st.file_uploader("Choisir un fichier CSV ou Excel", type=["csv", "xlsx"])
        if fichier is not None:
            if fichier.name.endswith(".csv"):
                df_stocks = pd.read_csv(fichier)
            else:
                df_stocks = pd.read_excel(fichier)
            st.success(f" Fichier chargé : {df_stocks.shape[0]} mois")
            st.dataframe(df_stocks, use_container_width=True)

    # ── Lancement ──
    if df_stocks is not None and st.button(" Analyser les stocks", type="primary"):
        try:
            # Validation
            df_stocks['Stock_Initial'] = pd.to_numeric(df_stocks['Stock_Initial'])
            df_stocks['Stock_Final'] = pd.to_numeric(df_stocks['Stock_Final'])

            if (df_stocks['Stock_Initial'] < df_stocks['Stock_Final']).any():
                st.warning(" Certains stocks finaux dépassent les stocks initiaux — vérifiez vos données.")

            # Analyse
            df_resultats = analyser_stocks_mensuels(df_stocks)
            df_recommandations = generer_recommandations(df_resultats)

            # ── KPIs ──
            st.markdown("---")
            st.subheader(f" Résultats — {nom_produit}")

            # Filtrer les valeurs numériques pour les métriques
            dm_numeriques = pd.to_numeric(df_resultats['Durée Moyenne (j)'], errors='coerce').dropna()
            tr_numeriques = pd.to_numeric(df_resultats['Taux de Rotation'], errors='coerce').dropna()

            col1, col2, col3, col4 = st.columns(4)
            col1.metric(" Stock moyen global", f"{df_resultats['Stock Moyen'].mean():.0f} unités")
            col2.metric(" Taux rotation moyen", f"{tr_numeriques.mean():.2f}")
            col3.metric("️ Durée moyenne globale", f"{dm_numeriques.mean():.1f} jours")
            col4.metric(" Total vendu", f"{df_resultats['Qté Vendue'].sum():,} unités")

            # ── Tableau résultats ──
            st.markdown("####  Tableau de bord mensuel")
            st.dataframe(df_resultats, use_container_width=True)

            # ── Graphiques ──
            st.markdown("####  Visualisations")

            fig, axes = plt.subplots(2, 2, figsize=(14, 10))

            mois_list = df_resultats['Mois'].tolist()
            x = range(len(mois_list))

            # Graphique 1 — Stocks initial et final
            axes[0, 0].plot(x, df_resultats['Stock Initial'], 'o-',
                           color='steelblue', label='Stock Initial', linewidth=2)
            axes[0, 0].plot(x, df_resultats['Stock Final'], 's-',
                           color='tomato', label='Stock Final', linewidth=2)
            axes[0, 0].fill_between(x, df_resultats['Stock Initial'],
                                    df_resultats['Stock Final'], alpha=0.2, color='steelblue')
            axes[0, 0].set_xticks(x)
            axes[0, 0].set_xticklabels(mois_list, rotation=30, ha='right')
            axes[0, 0].set_title("Évolution des stocks")
            axes[0, 0].set_ylabel("Unités")
            axes[0, 0].legend()

            # Graphique 2 — Quantités vendues
            axes[0, 1].bar(x, df_resultats['Qté Vendue'], color='mediumseagreen', edgecolor='white')
            axes[0, 1].set_xticks(x)
            axes[0, 1].set_xticklabels(mois_list, rotation=30, ha='right')
            axes[0, 1].set_title("Quantités vendues par mois")
            axes[0, 1].set_ylabel("Unités")
            for i, v in enumerate(df_resultats['Qté Vendue']):
                axes[0, 1].text(i, v + 5, str(v), ha='center', fontsize=8)

            # Graphique 3 — Taux de rotation
            axes[1, 0].plot(x, df_resultats['Taux de Rotation'], 'D-',
                           color='darkorange', linewidth=2, markersize=8)
            axes[1, 0].axhline(y=df_resultats['Taux de Rotation'].mean(),
                               color='red', linestyle='--',
                               label=f"Moyenne = {df_resultats['Taux de Rotation'].mean():.2f}")
            axes[1, 0].set_xticks(x)
            axes[1, 0].set_xticklabels(mois_list, rotation=30, ha='right')
            axes[1, 0].set_title("Taux de rotation mensuel")
            axes[1, 0].set_ylabel("Taux de rotation")
            axes[1, 0].legend()

            # Graphique 4 — Durée moyenne avec zones
            dm_values = pd.to_numeric(df_resultats['Durée Moyenne (j)'], errors='coerce').fillna(30)
            couleurs_dm = []
            for val in dm_values:
                if val < 15:
                    couleurs_dm.append('tomato')
                elif val <= 25:
                    couleurs_dm.append('mediumseagreen')
                else:
                    couleurs_dm.append('orange')

            axes[1, 1].bar(x, dm_values, color=couleurs_dm, edgecolor='white')
            axes[1, 1].axhline(y=15, color='red', linestyle='--', alpha=0.7, label='Seuil min (15j)')
            axes[1, 1].axhline(y=25, color='orange', linestyle='--', alpha=0.7, label='Seuil max (25j)')
            axes[1, 1].set_xticks(x)
            axes[1, 1].set_xticklabels(mois_list, rotation=30, ha='right')
            axes[1, 1].set_title("Durée moyenne de stock (jours)")
            axes[1, 1].set_ylabel("Jours")
            axes[1, 1].legend()

            plt.suptitle(f"Analyse des stocks — {nom_produit}", fontsize=14, fontweight='bold')
            plt.tight_layout()
            st.pyplot(fig)

            # ── Graphique interactif Plotly ──
            st.markdown("####  Tableau de bord interactif")
            fig_plotly = go.Figure()

            fig_plotly.add_trace(go.Scatter(
                x=mois_list, y=df_resultats['Stock Initial'],
                mode='lines+markers', name='Stock Initial',
                line=dict(color='steelblue', width=2)
            ))
            fig_plotly.add_trace(go.Scatter(
                x=mois_list, y=df_resultats['Stock Final'],
                mode='lines+markers', name='Stock Final',
                line=dict(color='tomato', width=2)
            ))
            fig_plotly.add_trace(go.Bar(
                x=mois_list, y=df_resultats['Qté Vendue'],
                name='Qté Vendue', opacity=0.5,
                marker_color='mediumseagreen', yaxis='y2'
            ))

            fig_plotly.update_layout(
                title=f"Évolution des stocks — {nom_produit}",
                xaxis_title="Mois",
                yaxis_title="Stock (unités)",
                yaxis2=dict(title="Qté Vendue", overlaying='y', side='right'),
                legend=dict(x=0, y=1.1, orientation='h'),
                hovermode='x unified'
            )
            st.plotly_chart(fig_plotly, use_container_width=True)

            # ── Recommandations ──
            st.markdown("---")
            st.subheader("Recommandations")
            st.dataframe(df_recommandations, use_container_width=True)

            # ── Anticipation mois suivant ──
            st.markdown("---")
            st.subheader("Anticipation du mois suivant")
            dernier_tr = df_resultats['Taux de Rotation'].iloc[-1]
            dernier_mois = df_resultats['Mois'].iloc[-1]

            if dernier_tr > 0:
                duree_anticipee = 30 / dernier_tr
                st.info(f"""
                Sur la base du taux de rotation de **{dernier_mois}** ($T_R = {dernier_tr:.3f}$),
                la durée estimée du stock pour le mois suivant est :
                
                $$D_{{moyenne}} = \\frac{{30}}{{{dernier_tr:.3f}}} \\approx {duree_anticipee:.1f} \\text{{ jours}}$$
                """)
                if duree_anticipee < 15:
                    st.error("Stock insuffisant prévu — planifiez un réapprovisionnement urgent.")
                elif duree_anticipee <= 25:
                    st.success("Stock optimal prévu pour le mois suivant.")
                else:
                    st.warning("Stock excessif prévu — réduisez les commandes pour libérer des liquidités.")

            # ── Export résultats ──
            st.markdown("---")
            csv = df_resultats.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Télécharger les résultats (CSV)",
                data=csv,
                file_name=f"stocks_{nom_produit}.csv",
                mime='text/csv'
            )

        except Exception as e:
            st.error(f"Erreur : {str(e)}")
            st.info("Vérifiez que les données sont correctement saisies.")


# ─────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    afficher_module4()
# CashOptim
Plateforme d'optimisation de la gestion de trésorerie simple et intuitif 
# CashOptim – Plateforme d'optimisation de trésorerie

> 🥈 **2ᵉ prix** du concours « Partage ton projet » de la Confédération des élèves, étudiants et stagiaires africains au Maroc (CESAM), section Tanger.

**[Accéder à la démo en ligne]([LIEN_DE_LA_DEMO](https://cashoptim-lassine.streamlit.app/))** ·

![Aperçu de CashOptim](CashOptim.png)

## Présentation

CashOptim est une application web d'aide à la décision pour la gestion de trésorerie d'une entreprise. Elle réunit dans un seul tableau de bord Streamlit des méthodes de machine learning, de finance quantitative et de recherche opérationnelle.

Projet réalisé dans le cadre du projet intégré de la filière Modélisation et Informatique Scientifique de l'École Mohammadia d'Ingénieurs (EMI), Rabat.

## Fonctionnalités

L'application est organisée en sept modules :

| Module | Rôle | Méthode |
|---|---|---|
| 1 | Prévision des bénéfices | Régression Ridge |
| 2 | Sélection des fournisseurs | TOPSIS |
| 3 | Optimisation du transport | Méthode MODI |
| 4 | Gestion des stocks | [à préciser] |
| 5 | Optimisation de la production | Algorithme du simplexe |
| 6 | Gestion des excédents de trésorerie | Portefeuille de Markowitz |
| 7 | Gestion des excédents de trésorerie | MEDAF |

## Technologies

Python · Streamlit · [pandas, NumPy, SciPy, scikit-learn : garder seulement ce qui est dans requirements.txt]

## Lancer le projet en local

```bash
git clone https://github.com/VOTRE_NOM/CashOptim.git
cd CashOptim
pip install -r requirements.txt
streamlit run app.py
```

L'application s'ouvre dans le navigateur à l'adresse http://localhost:8501.

## Structure du dépôt

```
├── app.py                      # Tableau de bord Streamlit
├── module1_regression_ridge.py
├── module2_topsis.py
├── module3_modi.py
├── module4_stocks.py
├── module5_simplex.py
├── module6_markowitz.py
├── module7_medaf.py
├── requirements.txt
└── CashOptim.png
```

## Remarque sur la démo

L'application est hébergée gratuitement : si elle est restée inactive, elle se met en veille et le premier chargement peut prendre quelques dizaines de secondes.

## Auteur

**Lassine SAVANÉ** – Élève ingénieur, École Mohammadia d'Ingénieurs (Rabat)
[LinkedIn]([LIEN_LINKEDIN](https://linkedin.com/in/lassine-savan\%C3\%A9-4a6914377)) · lassine.savane@student.emi.ac.ma

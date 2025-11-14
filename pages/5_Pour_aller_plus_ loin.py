import streamlit as st

st.title("Conclusion & Axes de Développement")

# ============================
# 1. Conclusion générale
# ============================

st.header("5.1. Conclusion générale")

st.markdown(
    """
Ce projet a permis de couvrir l’ensemble de la chaîne de valeur de la donnée :  
de l’exploration des données brutes à la modélisation en flocon, jusqu’à la
construction d’un rapport Power BI complet et orienté métier.

La démarche a abouti à :
- une compréhension fine de la structure hétérogène des données issues de data.gouv ;
- un modèle de données robuste, normalisé et documenté ;
- l’élaboration d’indicateurs clés (accidentalité, mortalité, gravité, tendances) ;
- une visualisation structurée autour de cinq axes d’analyse complémentaires.

Cette architecture permet une lecture claire, fiable et actionnable du phénomène
des accidents routiers en France.
    """
)

st.divider()

# ============================
# 2. Axes de développement
# ============================

st.header("5.2. Axes de développement envisagés")

st.markdown(
    """
Bien que le rapport livré soit fonctionnel et complet, plusieurs pistes d’évolution
peuvent renforcer sa profondeur analytique et son niveau de maturité data.

### a. Enrichir les KPI et analyses
- Intégration de nouveaux indicateurs (taux d’incidence, exposition par population, taux d’usagers impliqués).  
- Analyse de la concentration des accidents (indice de Herfindahl, clustering géographique).  
- Développement d’indicateurs territoriaux normalisés (accidents / habitants, accidents / km de route, etc.).

### b. Rapprocher les usagers accidentés de la population réelle
- Importer des données externes (INSEE) pour comparer :
  - les usagers impliqués vs population réelle,
  - les tranches d’âge à risque,
  - les comportements selon les territoires.
- Permettre une vraie **mise en perspective du risque**, et non seulement du volume d’accidents.

### c. Ouverture vers des modèles prédictifs
- Construction de modèles de **machine learning** pour :
  - prédire la gravité d’un accident selon son contexte ;
  - détecter des facteurs aggravants ;
  - anticiper les zones à risque (approche géospatial + séries temporelles).

### d. Automatisation de la chaîne d’acquisition
- Automatisation du téléchargement via **API data.gouv**.  
- Création d’un pipeline automatisé (Power Automate, Python ou Azure Data Factory).  
- Rafraîchissement automatique du modèle Power BI.

### e. Intégration de nouveaux jeux de données
- Données météo historiques (Météo France / API publiques).  
- Trafic routier, vitesses relevées, périodes de travaux, données radars.  
- Signalements Waze / OpenStreetMap pour enrichir le contexte territorial.

### f. Amélioration des pages du rapport
- Ajouter une page “Focus département” ou “Focus ville”.  
- Intégrer des scénarios simulés (What-if) : impact d’une baisse de vitesse, saisonnalité, etc.  
- Créer des visuels narratifs pour faciliter la prise de décision.

Ces évolutions permettraient de transformer ce rapport en un véritable outil
d’aide à la décision stratégique pour la sécurité routière.
    """
)

st.divider()

# ============================
# 3. Mot de clôture
# ============================

st.header("5.3. Mot de clôture")

st.markdown(
    """
Ce projet démontre qu’une approche structurée — exploration, modélisation,
transformation et visualisation — permet de transformer des fichiers bruts
hétérogènes en un ensemble cohérent de connaissances exploitables.

Les axes d’amélioration proposés montrent qu'il existe encore un fort potentiel
d’enrichissement, notamment via l’automatisation et l’intégration de données
complémentaires.  

"""
)


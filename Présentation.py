import streamlit as st

# --- Configuration de la Page ---
st.set_page_config(
    page_title="Projet Analytics Engineer - Accidents Routiers",
    initial_sidebar_state="expanded",
)

# --- Contenu de la Page d'Accueil : Présentation du Projet ---
st.title("Analyse des Accidents Routiers en France")
st.subheader("Un projet d’Analytics Engineering au service de la sécurité routière")
st.markdown("---")

# Section 1 : Contexte et Objectifs
st.header("1. Contexte et objectifs du projet")

col1, col2 = st.columns([2, 1])

with col1:
    st.write(
        """
        Chaque année, le gouvernement français publie les données détaillées des 
        **accidents corporels de la circulation routière**. Ces données sont disponibles 
        en **open data** sur la plateforme officielle [data.gouv.fr](https://www.data.gouv.fr).

        Dans ce projet, je travaille sur les **dix dernières années complètes** de données 
        (de **2012 à 2022**). L’objectif est de construire un **outil d’aide à la décision** 
        permettant aux acteurs de la sécurité routière de :
        
        - Suivre l’**évolution de l’accidentalité** dans le temps  
        - Mieux comprendre les **facteurs de risque** (météo, luminosité, type de route, etc.)  
        - Identifier les **profils d’usagers** les plus exposés  
        - Prioriser les **actions de prévention** et d’aménagement du territoire  
        """
    )

with col2:
    st.info(
        """
        **Série temporelle :**  
        Données : 2012 → 2022  
        2022 étant la dernière année avec données complètes  
        """
    )

with st.expander("Problématique générale", expanded=True):
    st.markdown(
        """
        > Comment exploiter les données d’accidents routiers pour construire un 
        > **Data Warehouse** et un **Dashboard** permettant de mieux cibler les politiques 
        > de sécurité routière (zones à risque, périodes critiques, catégories d’usagers, etc.) ?
        """
    )

st.markdown("---")

# Section 2 : Cadre de la formation et rôle
st.header("2. Le rôle d'Analytics Engineer")

st.info(
    """
    Ce projet est réalisé dans le cadre du cursus **Analytics Engineer** et vise à 
    valider la **maîtrise de bout en bout de la chaîne de valeur de la donnée** :
    récupération, modélisation, intégration, exposition BI et storytelling.
    """
)

st.markdown(
    """
    Les grandes étapes du projet sont les suivantes :

    1. **Étape 1 – Exploration de données non structurées**  
       - Télécharger les données brutes depuis **data.gouv.fr**  
       - Comprendre la **structure**, la **qualité** et les **limitations** des données  
       - Identifier les **traitements de nettoyage** nécessaires

    2. **Étape 2 – Modélisation des données**  
       - Concevoir un **modèle relationnel** (3NF / dénormalisé)  
       - Préparer un **schéma en étoile** pour le Data Warehouse

    3. **Étape 3 – Construction du pipeline ETL/ELT**  
       - **Extraction** des fichiers CSV bruts  
       - **Transformation** (fusion des tables, encodage des modalités, normalisation des formats)  
       - **Chargement** dans une base SQL (schéma en étoile)

    4. **Étape 4 – Dashboard & Soutenance**  
       - Création d’un **Dashboard Power BI / autre outil BI**  
       - Production d’une **soutenance** et d’un **rapport écrit** (cette application Streamlit)
    """
)

# Section 3 : Périmètre fonctionnel du Dashboard
st.header("3. Périmètre fonctionnel du futur Dashboard")

st.markdown(
    """
    Le Dashboard visera à répondre à plusieurs questions clés :

    - **Tendances temporelles :**  
      Comment évoluent les nombres d’accidents, de tués et de blessés dans le temps ?

    - **Gravité et profils d’usagers :**  
      Quelles sont les catégories d’usagers les plus touchées (piétons, conducteurs, 2RM, PL, etc.) ?  
      Quelle est la répartition des **niveaux de gravité** (`grav`) ?

    - **Localisation et environnement :**  
      Quelles zones (départements, types de routes) sont les plus accidentogènes ?  
      Quel est l’impact de la **météo** (`atm`) et de la **luminosité** (`lum`) ?

    - **Véhicules & comportements :**  
      Quels types de véhicules (`catv`) sont les plus impliqués ?  
      Y a-t-il des signaux sur les **manœuvres** (`manv`) ou les **équipements de sécurité** (`secu1/2/3`) ?
    """
)

st.markdown("---")

# Section 4 : Stack technique mobilisée
st.header("4. Stack technique")

col1, col2, col3 = st.columns(3)

with col1:
    st.info("**Ingénierie de la donnée**\n- Python\n- SQL")

with col2:
    st.info("**Modélisation & Stockage**\n- UML\n- M / Power Query")

with col3:
    st.info("**Visualisation**\n- Power BI / DAX\n- Streamlit")


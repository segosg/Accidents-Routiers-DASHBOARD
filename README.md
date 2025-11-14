# Dashboard d'Analyse des Accidents Routiers en France

## Contexte du Projet : Analytics Engineer

Ce projet a été réalisé dans le cadre de la formation **Analytics Engineer** pour démontrer la maîtrise de la chaîne de valeur complète de la donnée, de l'extraction à la Business Intelligence (BI).

L'objectif est de développer un outil décisionnel permettant au gouvernement français d'analyser les tendances, les facteurs de risque (conditions météorologiques, luminosité, localisation) et la gravité des accidents corporels de la circulation routière sur les 10 dernières années.

---

## Stack Technique

| Catégorie | Outil / Technologie | Rôle dans le Pipeline |
| :--- | :--- | :--- |
| **Ingénierie des Données** | **Python (Pandas)** | Extraction et Consolidation des 40 fichiers CSV bruts. |
| **Modélisation & Stockage** | **PostgreSQL** & **Schéma en Étoile** | Data Warehouse (Stockage des tables brutes) et modélisation optimisée pour la BI. |
| **Transformation (ETL/ELT)** | **Power Query (Power BI)** | Nettoyage, décodage des variables numériques et construction du Schéma en Étoile. |
| **Visualisation (Dashboard)** | **Streamlit** (pour le rapport de projet) & **Power BI** (pour le Dashboard final) | Présentation interactive du projet et des analyses. |

---

## Accès à l'Application Déployée

L'application de rapport de projet est déployée sur Streamlit Community Cloud et est accessible ici :

➡️ **[(https://accidents-routiers-dashboard.streamlit.app/)]**

## Structure du Répertoire

Le code est organisé pour respecter la structure des pages Streamlit :
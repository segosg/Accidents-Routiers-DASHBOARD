import streamlit as st

st.title("Étape 2 – Modélisation conceptuelle (UML)")
st.subheader("Structure globale du modèle de données et choix du modèle en flocon")
st.markdown("---")

# SECTION 1 — Objectif
st.header("2.1. Objectif de la modélisation")

st.markdown(
    """
    L’objectif de cette étape est de définir la **structure conceptuelle** du futur modèle analytique,
    avant toute transformation technique dans Power Query.

    Nous adoptons ici une démarche **UML / Modèle Conceptuel de Données (MCD)**
    afin de :
    
    - identifier les entités importantes  
    - définir leurs relations  
    - structurer l’information autour d’un **événement central : l’accident**  
    - préparer l’organisation du modèle en **flocon** pour Power BI  
    """
)

st.markdown("---")

# SECTION 2 — Choix de l'entité centrale
st.header("2.2. Entité centrale : l’Accident")

st.markdown(
    """
    L’analyse repose sur l’événement **Accident**, présent dans la table `caracteristiques`.

    Cette entité est choisie comme **table de faits** car elle représente :

    - l’unité d’analyse principale dans notre cas d'usage 
    - un événement objectivement mesurable  
    - un point d’entrée naturel pour toutes les analyses (temporalité, lieu, gravité…)

    L’identifiant unique de cette entité est : **`Accident_Id`**.
    """
)

st.info("L’ensemble du modèle s’articule autour de cette entité factuelle principale.")

st.markdown("---")

# SECTION 3 — Dimensions rattachées à l’accident
st.header("2.3. Dimensions descriptives rattachées à l’Accident")

st.markdown(
    """
    Autour de l’entité centrale **Accident**, trois entités principales viennent enrichir sa description :

    *1. Véhicules impliqués (`vehicules`)*  
    Décrit les véhicules présents dans l’accident : catégorie, motorisation, manœuvre, obstacles, etc.  
    Relation : **1 Accident → N Véhicules**

    *2. Usagers impliqués (`usagers`)*  
    Décrit les personnes impliquées : âge, sexe, gravité, catégorie d’usager, équipements…  
    Relation : **1 Accident → N Usagers**

    *3. Lieu de l’accident (`lieux`)*  
    Décrit le contexte routier : type de route, surface, profil, intersection, circulation…  
    Relation : **1 Accident → 1 Lieu** (ou N selon années — mais conceptuellement : description du lieu)

    Bien que certaines de ces tables contiennent plusieurs lignes par accident,
    elles **décrivent** l’accident.  
    **Elles jouent donc le rôle de dimensions descriptives** dans un modèle centré accident.
    """
)

st.success(
    """
    Dans ce modèle, *Accident* est la seule table de faits.  
    Usagers, Véhicules et Lieux sont considérés comme des **dimensions
      (ou entités descriptives)** car elles enrichissent l’événement.
    """
)

st.markdown("---")

# SECTION 4 — Construction du modèle : dimensions dérivées & modèle en flocon
st.header("2.4. Dimensions dérivées et modèle en flocon")

st.markdown(
    """
    Les données brutes issues de **caractéristiques**, **usagers**, **véhicules** et **lieux**
    contiennent de nombreux *codes métiers* (`lum`, `atm`, `catu`, `catv`, `grav`, `surf`, etc.)
    qui ne sont pas directement interprétables pour l’analyse.

    Afin d’obtenir un modèle clair, fiable et évolutif, j'ai choisi de **normaliser ces codes dans des tables de dimensions dédiées** :
    - `lum` → `Dim_luminosite`  
    - `atm` → `Dim_meteo`  
    - `catv` → `Dim_categorie_vehicule`  
    - `catu` → `Dim_categorie_usager`  
    - `grav` → `Dim_gravite`  
    - etc.

    ---
    ### Les avantages du modèle en flocons 

    Dans un schéma en étoile classique, une table de faits est entourée de quelques dimensions.
    Toutefois, dans ce projet :

    - les tables **Usagers**, **Véhicules** et **Lieux**
      sont elles-mêmes rattachées à l’accident (`Accident_Id`)
    - chaque table contient des **codes métiers** nécessitant des dimensions complémentaires

    → Le modèle se structure naturellement en **flocon (Snowflake Schema)**.

    **Structure retenue :**
    - `F_Accident` = table centrale (faits)  
    - `D_Usager`, `D_Vehicule`, `D_Lieu` = premières dimensions  
    - Dimensions métiers (`Dim_meteo`, `Dim_luminosite`, `Dim_categorie_vehicule`, etc.) = second niveau  

    **Ce choix permet :**
    - une **meilleure lisibilité** des données
    - une **meilleure évolutivité** (ajout de libellés sans modifier les faits)  
    - une **réduction des redondances**  
    - une **flexibilité analytique élevée** (création de catégories, hiérarchisation, segmentations personnalisées)  
    """
)

st.markdown("---")

# SECTION 5 — Diagramme Mermaid
st.header("2.4. Représentation graphique")
st.subheader("Diagramme Mermaid")

st.markdown(
    """ 
    J’ai choisi d’utiliser Mermaid car cet outil permet de produire des schémas UML directement à partir d’un format textuel.
Cette approche facilite la maintenance, le versionnement et la reproductibilité du modèle, tout en offrant une représentation claire et structurée de l’architecture de données.
    """
)

with st.expander("Afficher le code Mermaid complet", expanded=False):

    mermaid_code = """```mermaid
erDiagram

    %% ========================
    %% TABLE DE FAITS
    %% ========================

    F_Accident {
        string Accident_Id PK
        datetime DateHeure
        int lum      FK
        int atm      FK
        int col      FK
        int agg      FK
        int int_code FK
        string dep
        string com
        string Region
        float lat
        float long
    }

    %% ========================
    %% DIMENSIONS "DIRECTES"
    %% ========================

    D_Temps {
        datetime Date_Heure_Minute_Source PK
        int An_AA
        string Nom_Mois
        int Mois_Numero
        int Jour_Semaine_Numero
        string Jour_Semaine
        string Periode_Journee
        string Heure_Minute_Format
        int Heure
    }

    D_Agglomeration {
        int id_agg PK
        string agg_libelle
    }

    D_Luminosite {
        int id_lum PK
        string lum_libelle
    }

    D_Meteo {
        int id_atm PK
        string atm_libelle
    }

    D_Collision {
        int id_col PK
        string col_libelle
    }

    D_Intersection {
        int id_int PK
        string int_libelle
    }

    D_Surface {
        int id_surf PK
        string surf_libelle
    }

    D_Categorie_Route {
        int id_catr PK
        string catr_libelle
    }

    D_Infra {
        int id_infra PK
        string infra_libelle
    }

    D_Situation {
        int id_situ PK
        string situ_libelle
    }

    D_Profil_Route {
        int id_prof PK
        string prof_libelle
    }

    %% ========================
    %% DIMENSIONS DESCRIPTIVES
    %% (USAGERS / VEHICULES / LIEUX)
    %% ========================

    D_Usager {
        string Usager_ID_Unique PK
        string Accident_Id FK
        string id_vehicule FK
        int place
        int catu      FK
        int grav      FK
        int sexe      FK
        int an_naissance
        int trajet    FK
        int locp      FK
        int etatp     FK
        string actp   FK
        int Age_Accident
    }

    D_Vehicule {
        string id_vehicule PK
        string Accident_Id FK
        string num_veh
        int senc      FK
        int catv      FK
        int obs       FK
        int obsm      FK
        int choc      FK
        int manv      FK
        int motor     FK
    }

    D_Lieu {
        string Accident_Id PK
        int catr      FK
        string voie
        string v1
        string v2
        int circ      FK
        int nbv
        int prof      FK
        int plan      FK
        float lartpc
        string larrout
        int surf      FK
        int infra     FK
        int situ      FK
        string env1
        int vma
    }

    %% ========================
    %% DIMENSIONS CODIFIÉES (SNOWFLAKE)
    %% ========================

    D_Categorie_Usager {
        int id_catu PK
        string catu_libelle
    }

    D_Gravite {
        int id_grav PK
        string grav_libelle
    }

    D_Sexe {
        int id_sexe PK
        string sexe_libelle
    }

    D_Age {
        int Age PK
        string Tranche_Age
        int Ordre_Tranche_Age
    }

    D_Action_Pieton {
        string id_actp PK
        string actp_libelle
    }

    D_Localisation_Pieton {
        int id_locp PK
        string locp_libelle
    }

    D_Etat_Pieton {
        int id_etatp PK
        string etatp_libelle
    }

    D_Trajet {
        int id_trajet PK
        string trajet_libelle
    }

    D_Categorie_Vehicule {
        int id_catv PK
        string catv_libelle
        string Categorie_Analyse_Vehicule
        int Ordre_Categorie_Analyse_Vehicule
    }

    D_Obstacle_Fixe {
        int id_obs PK
        string obs_libelle
    }

    D_Obstacle_Mobile {
        int id_obsm PK
        string obsm_libelle
    }

    D_Manoeuvre {
        int id_manv PK
        string manv_libelle
    }

    D_Sens_Circulation {
        int id_senc PK
        string senc_libelle
    }

    %% ========================
    %% RELATIONS – NIVEAU FAIT
    %% ========================

    F_Accident ||--o{ D_Usager   : "1 accident / N usagers"
    F_Accident ||--o{ D_Vehicule : "1 accident / N véhicules"
    F_Accident ||--|| D_Lieu     : "1 accident / 1 lieu"

    D_Temps ||--o{ F_Accident        : "DateHeure → Dim_Temps"
    D_Agglomeration ||--o{ F_Accident: "agg → id_agg"
    D_Luminosite ||--o{ F_Accident   : "lum → id_lum"
    D_Meteo ||--o{ F_Accident       : "atm → id_atm"
    D_Collision ||--o{ F_Accident    : "col → id_col"
    D_Intersection ||--o{ F_Accident : "int_code → id_int"

    %% ========================
    %% RELATIONS – SNOWFLAKE : USAGERS
    %% ========================

    D_Categorie_Usager ||--o{ D_Usager : "id_catu → catu"
    D_Gravite ||--o{ D_Usager         : "id_grav → grav"
    D_Sexe ||--o{ D_Usager            : "id_sexe → sexe"
    D_Age ||--o{ D_Usager             : "Age → Age_Accident"
    D_Action_Pieton ||--o{ D_Usager   : "id_actp → actp"
    D_Localisation_Pieton ||--o{ D_Usager : "id_locp → locp"
    D_Etat_Pieton ||--o{ D_Usager     : "id_etatp → etatp"
    D_Trajet ||--o{ D_Usager          : "id_trajet → trajet"

    %% ========================
    %% RELATIONS – SNOWFLAKE : VEHICULES
    %% ========================

    D_Categorie_Vehicule ||--o{ D_Vehicule   : "id_catv → catv"
    D_Obstacle_Fixe ||--o{ D_Vehicule       : "id_obs → obs"
    D_Obstacle_Mobile ||--o{ D_Vehicule     : "id_obsm → obsm"
    D_Manoeuvre ||--o{ D_Vehicule          : "id_manv → manv"
    D_Sens_Circulation ||--o{ D_Vehicule   : "id_senc → senc"
    D_Motorisation ||--o{ D_Vehicule       : "id_motor → motor"

    %% ========================
    %% RELATIONS – SNOWFLAKE : LIEUX
    %% ========================

    D_Categorie_Route ||--o{ D_Lieu : "id_catr → catr"
    D_Circulation ||--o{ D_Lieu    : "id_circ → circ"
    D_Surface ||--o{ D_Lieu       : "id_surf → surf"
    D_Infra ||--o{ D_Lieu         : "id_infra → infra"
    D_Situation ||--o{ D_Lieu     : "id_situ → situ"
    D_Profil_Route ||--o{ D_Lieu  : "id_prof → prof"
```"""

    st.text_area(
        "Code Mermaid du modèle (copiable dans VS Code / Markdown)",
        mermaid_code,
        height=300,  
    )


# ZONE D'AFFICHAGE DU SCHÉMA (image)
st.subheader("Représentation simplifiée du modèle")

st.image("images/modele_simplifie.png", caption="Modèle de données simplifié", use_container_width=True)

st.markdown("---")

# SECTION 6 — Conclusion
st.header("2.5. Conclusion")

st.markdown(
    """
    La modélisation conceptuelle repose sur :

    - **une table centrale** : l’Accident  
    - **trois dimensions descriptives** : Usagers, Véhicules, Lieu  
    - **de nombreuses dimensions métiers** : issues de la normalisation des codes  
    - un modèle **en flocon**, plus adapté qu’un schéma en étoile classique pour ce type de données riches et hétérogènes  

    Cette structure UML servira de base à la mise en œuvre des transformations
       dans Power Query (Étape 3), et à la création du modèle tabulaire dans Power BI.
    """
)

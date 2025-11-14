
```mermaid
erDiagram
    
    
    %% ===================================
    %% TABLES DE FAITS & DIMENSIONS PRINCIPALES
    %% ===================================

    %% Dimensions contextuelles (Haut du diagramme)
    D_Temps {
        datetime Date_Heure_Minute_Source PK
        string Periode_Journee
    }
    D_Luminosite {
        int id_lum PK
        string lum_libelle
    }
    D_Meteo {
        int id_atm PK
        string atm_libelle
    }
    D_Agglomeration {
        int id_agg PK
        string agg_libelle
    }

    %% Fait Central (Centre du diagramme)
    F_Accident {
        string Accident_Id PK "Identifiant Unique"
        datetime DateHeure "Clé vers D_Temps"
        int lum FK "Clé vers D_Luminosite"
        int atm FK "Clé vers D_Meteo"
        int agg FK "Clé vers D_Agglomeration"
    }

    %% Dimensions Descriptives (Milieu du diagramme)
    D_Lieu {
        string Accident_Id PK "Clé vers F_Accident (1:1)"
        int catr FK "Clé vers D_Categorie_Route"
        int surf FK "Clé vers D_Surface"
    }
    D_Usager {
        string Usager_ID_Unique PK
        string Accident_Id FK "Clé vers F_Accident"
        int grav FK "Clé vers D_Gravite"
        int sexe FK "Clé vers D_Sexe"
    }
    D_Vehicule {
        string id_vehicule PK
        string Accident_Id FK "Clé vers F_Accident"
        int catv FK "Clé vers D_Categorie_Vehicule"
    }

    %% Dimensions de Lookup (Snowflake - Doivent s'afficher en bas)
    D_Gravite { int id_grav PK }
    D_Sexe { int id_sexe PK }
    D_Categorie_Vehicule { int id_catv PK }
    D_Categorie_Route { int id_catr PK }
    D_Surface { int id_surf PK }


    %% ===================================
    %% RELATIONS PRINCIPALES
    %% ===================================

    %% Fait central et ses dimensions contextuelles
    D_Temps ||--o{ F_Accident : est_survenu_le
    D_Luminosite ||--o{ F_Accident : a_luminosité
    D_Meteo ||--o{ F_Accident : a_météo
    D_Agglomeration ||--o{ F_Accident : a_agglomération

    %% Relations Fait -> Descriptives
    F_Accident ||--|| D_Lieu : se_déroule_sur
    F_Accident ||--o{ D_Usager : implique_usager
    F_Accident ||--o{ D_Vehicule : implique_véhicule

    %% Relations Snowflake (Inversion de sens pour forcer l'affichage en bas)
    D_Usager ||--o{ D_Gravite : a_gravité
    D_Usager ||--o{ D_Sexe : a_sexe
    D_Vehicule ||--o{ D_Categorie_Vehicule : a_catégorie
    D_Lieu ||--o{ D_Categorie_Route : a_catégorie
    D_Lieu ||--o{ D_Surface : a_surface

```
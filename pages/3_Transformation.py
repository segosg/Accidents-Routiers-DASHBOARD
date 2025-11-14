import streamlit as st

st.title("Étape 3 – Transformation des données (Power Query)")

# =========================================
# 1. Objectifs de la phase de transformation
# =========================================
st.header("3.1. Objectifs de la phase de transformation")

st.markdown(
    """
    Cette étape décrit en détail les **manipulations réalisées dans Power Query** pour préparer
    un jeu de données **homogène** sur l’ensemble de la période 2012–2022.

    Elle fait directement écho aux constats de la **phase d’analyse exploratoire** :
    - formats hétérogènes selon les années (par ex. heure `hrmn`, structure des fichiers 2012–2018 vs 2019–2021 vs 2022) ;
    - types de données incohérents (coordonnées GPS en texte ou en numérique, codes de département variables) ;
    - colonnes présentes ou absentes selon les millésimes.

    L’objectif de la transformation est de :
    - **harmoniser les structures** des fichiers bruts par période ;
    - **corriger et standardiser les formats** (dates/heures, départements, coordonnées GPS…) ;
    - **fusionner** les différentes périodes en tables unifiées 2012–2022 ;
    - préparer les données pour le **modèle en flocon** présenté précédemment.
    """
)

st.info(
    "Les requêtes Power Query sont organisées par grands blocs temporels "
    "(2012–2018, 2019–2021, 2022), puis fusionnées dans une table unifiée 2012–2022 "
    "pour chaque entité principale."
)

st.markdown("---")

# =========================================
# 2. Table Caractéristiques : harmonisation temporelle & géographique
# =========================================
st.header("3.2. Table Caractéristiques : harmonisation temporelle et géographique")

st.markdown(
    """
    La table **Caractéristiques** constitue la base de la **table de faits Accident**.
    Elle agrège, pour chaque accident, les informations de contexte **temporel**, **géographique**
    et **environnementale**.

    Compte tenu des évolutions du format source, trois familles de requêtes Power Query ont été utilisées :
    - `caracteristiques 2012-2018`  
    - `caracteristiques 2019-2021`  
    - `caracteristiques 2012-2022` (qui intègre **2022** puis combine toutes les périodes)

    #### 3.2.1. Harmonisation des formats d’heure (`hrmn`)

    Lors de l’analyse exploratoire, il est apparu que l’heure était fournie :
    - soit au format **entier sur 3 ou 4 caractères** (ex : `930`, `0930`) ;
    - soit déjà au format **temps** selon les années.

    Une étape Power Query standardise le champ `hrmn` sur la période 2012–2018 :
    - ajout de zéros à gauche pour forcer un format `hhmm` ;
    - conversion finale en type `time`.

    De même, pour 2019–2021 et 2022, le type est harmonisé afin de permettre la création d’une
    **clé temporelle unifiée**.
    """
)

with st.expander("Extrait – Standardisation de l'heure (2012–2018)", expanded=False):
    st.code(
        '''
// Extrait de la requête "caracteristiques 2012-2018"
#"Format de l'heure standardisé" = Table.TransformColumns(
    #"Colonne de tables développée1",
    {
        {
            "hrmn",
            each
                if _ = null or Text.Length(Text.Trim(Text.From(_))) = 0 then
                    null
                else if Text.Length(Text.From(_)) = 3 then
                    "0" & Text.From(_)
                else if Text.Length(Text.From(_)) = 2 then
                    "00" & Text.From(_)
                else if Text.Length(Text.From(_)) = 1 then
                    "000" & Text.From(_)
                else
                    Text.From(_),
            type text
        }
    }
),
#"Type modifié" = Table.TransformColumnTypes(#"Format de l'heure standardisé", {{"hrmn", type time}})
        ''',
        language="m",
    )

st.markdown(
    """
    #### 3.2.2. Normalisation des codes départements (`dep`) et création de la région

    L’analyse exploratoire a mis en évidence plusieurs particularités :
    - codes à **3 caractères** avec un `0` final pour certains départements ;
    - besoin de gérer les cas spécifiques de la **Corse** (`201/202` → `2A/2B`) ;
    - présence de codes métropole / outre-mer.

    Les transformations appliquées :
    - **normalisation** de `dep` (suppression du zéro final, ajout de 0 à gauche pour les codes à un chiffre, etc.) ;
    - remplacement de `201` / `202` par `2A` / `2B` ;
    - création d’une colonne **`Région`** à partir du département normalisé ;
    - duplication en `dep - FR` pour l’usage dans les visuels géographiques (format `"DD, France"`).
    """
)

with st.expander("Extrait – Normalisation du département et ajout de la région", expanded=False):
    st.code(
        '''
// Remplacement des anciens codes Corse
#"Remplacement des codes Corse" = Table.ReplaceValue(
    DerniereEtapeAvantNormalisation, "201", "2A", Replacer.ReplaceText, {"dep"}
),
#"Remplacement des codes Corse 2" = Table.ReplaceValue(
    #"Remplacement des codes Corse", "202", "2B", Replacer.ReplaceText, {"dep"}
),

// Normalisation : ajout de 0 pour les codes à un seul chiffre
#"dep Normalisé Ajouté" = Table.AddColumn(
    #"Remplacement des codes Corse 2", "dep_normalise", each 
        let 
            TexteDep = Text.From([dep]),
            Longueur = Text.Length(TexteDep)
        in
            if Longueur = 1 then "0" & TexteDep else TexteDep,
    type text
),

// Ajout de la région à partir du département
#"Ajouter colonne Région" = Table.AddColumn(
    #"Colonne dep renommée", "Région", each 
        let CodeDep = [dep] in
        if List.Contains({"75","77","78","91","92","93","94","95"}, CodeDep) then "Île-de-France"
        else if List.Contains({"01","03","07","15","26","38","42","43","63","69","73","74"}, CodeDep) then "Auvergne-Rhône-Alpes"
        // ... autres régions ...
        else "Autre/Inconnu",
    type text
)
        ''',
        language="m",
    )

st.markdown(
    """
    #### 3.2.3. Correction des coordonnées GPS (`lat`, `long`)

    Les fichiers historiques fournissaient parfois `lat` et `long` :
    - sous forme de **chaînes de caractères**, parfois sans séparateur décimal ;
    - avec une virgule ou un point selon le millésime.

    Les étapes de transformation :
    - insertion du séparateur décimal manquant pour les anciens fichiers ;
    - remplacement des virgules par des points ;
    - conversion explicite en **nombre** avec la culture appropriée ;
    - paramétrage des champs en **Latitude / Longitude** côté modèle.

    Ces corrections garantissent une **géolocalisation exploitable** sur l’ensemble de la période.
    """
)

with st.expander("Extrait – Correction des coordonnées GPS", expanded=False):
    st.code(
        '''
// Exemple (2012–2018) : insertion de la virgule après 2 caractères
#"Coordonnées GPS corrigées" = Table.TransformColumns(
    #"Format du département corrigé",
    {
        {
            "lat",
            each if _ = null or Text.Length(Text.Trim(Text.From(_))) = 0 then null
                 else
                    let
                        texte = Text.From(_),
                        latCorrigée = Text.Insert(texte, 2, ",")
                    in
                        Number.FromText(latCorrigée, "fr-FR"),
            type number
        },
        {
            "long",
            each if _ = null or Text.Length(Text.Trim(Text.From(_))) = 0 then null
                 else
                    let
                        texte = Text.From(_),
                        longCorrigée = Text.Insert(texte, 2, ",")
                    in
                        Number.FromText(longCorrigée, "fr-FR"),
            type number
        }
    }
)
        ''',
        language="m",
    )

st.markdown(
    """
    #### 3.2.4. Construction de la date-heure unifiée et fusion des périodes

    Pour aboutir à une colonne **`DateHeure`** homogène :
    - création d’une date `DateUnifiee = #date([an], [mois], [jour])` ;
    - concaténation avec `hrmn` ;
    - conversion en **`datetime`**.

    Ensuite, les requêtes 2012–2018, 2019–2021 et 2022 sont combinées dans une table finale :

    - `caracteristiques 2012-2022`  
    - qui devient la base de la table **F_Accident** dans le modèle en flocon.
    """
)

with st.expander("Extrait – Construction de DateHeure et fusion 2012–2022", expanded=False):
    st.code(
        '''
// Fusion des périodes et construction de DateHeure
#"Requête ajoutée" = Table.Combine({#"Lignes filtrées", #"caracteristiques 2012-2018", #"caracteristiques 2019-2021"}),
#"Personnalisée ajoutée1" = Table.AddColumn(
    #"Requête ajoutée", "DateUnifiee", each #date([an], [mois], [jour])
),
#"Colonne fusionnée insérée" = Table.AddColumn(
    #"Personnalisée ajoutée1", "DateHeure",
    each Text.Combine({Text.From([DateUnifiee], "fr-FR"), Text.From([hrmn], "fr-FR")}, " "),
    type text
),
#"Type modifié" = Table.TransformColumnTypes(#"Colonne fusionnée insérée",{{"DateHeure", type datetime}}),
#"Colonnes supprimées" = Table.RemoveColumns(#"Type modifié",{"DateUnifiee", "hrmn", "an", "mois", "jour"})
        ''',
        language="m",
    )

st.markdown("---")

# =========================================
# 3. Table Lieux : alignement structurel & enrichissement
# =========================================
st.header("3.3. Table Lieux : alignement structurel 2012–2022")

st.markdown(
    """
    La table **Lieux** décrit la configuration de la route et de l’environnement immédiat
    de l’accident (type de route, nombre de voies, profil, surface, infrastructure, situation…).

    Là encore, plusieurs versions coexistent :
    - `lieux 2012-2018` : certaines colonnes absentes (`vma`, parfois `env1`) ;
    - `lieux 2012-2022` : combinaison des fichiers 2019–2022 avec la période historique.

    Principales opérations :
    - **typage cohérent** des colonnes (conversion en `Int64` pour les codes comme `catr`, `circ`, `surf`, etc.) ;
    - ajout de colonnes **manquantes** sous forme de `null` pour assurer une structure identique entre années (ex : `vma`, `env1`) ;
    - **reorder** des colonnes pour aligner la structure avant la **Table.Combine** ;
    - fusion finale dans la requête `lieux 2012-2022`, qui sert ensuite de base à la dimension **D_Lieu**.
    """
)

with st.expander("Extrait – Alignement de structure et fusion de Lieux", expanded=False):
    st.code(
        '''
// Exemple : ajout de colonnes manquantes sur 2012–2018
#"Personnalisée ajoutée" = Table.AddColumn(#"Colonnes renommées", "vma", each null),

// Pour 2019–2022 : ajout de env1 pour aligner la structure
#"Personnalisée ajoutée" = Table.AddColumn(#"Colonnes renommées", "env1", each null),

// Reorder pour harmoniser
#"Colonnes permutées" = Table.ReorderColumns(
    #"Personnalisée ajoutée",
    {"Source.Name", "Accident_Id", "catr", "voie", "v1", "v2",
     "circ", "nbv", "pr", "pr1", "vosp", "prof", "plan",
     "lartpc", "larrout", "surf", "infra", "situ", "env1", "vma"}
),

// Fusion des deux périodes
#"Requête ajoutée" = Table.Combine({#"Colonnes permutées", #"lieux 2012-2018"})
        ''',
        language="m",
    )

st.markdown("---")

# =========================================
# 4. Table Usagers : unification des profils individuels
# =========================================
st.header("3.4. Table Usagers : unification des profils individuels")

st.markdown(
    """
    La table **Usagers** contient une ligne par personne impliquée dans un accident.
    Elle est particulièrement sensible aux évolutions de structure :

    - 2012–2018 : colonnes `secu`, pas encore décomposées (`secu1`, `secu2`, `secu3`), absence de `id_usager` ;
    - 2019–2020 : apparition de `id_vehicule`, `secu1/2/3`, structure intermédiaire ;
    - 2021–2022 : format le plus récent, utilisé comme **référence**.

    Les transformations réalisées visent à :
    - **décomposer et compléter** les colonnes de sécurité (`secu1`, `secu2`, `secu3`) ;
    - créer des identifiants techniques (`id_usager`, `id_vehicule`) lorsque manquants ;
    - unifier le nom de l’année de naissance (`an_nais` → `an_naissance`) ;
    - filtrer les `Accident_Id` nuls ;
    - générer un **identifiant unique d’usager** exploitable dans les analyses.
    """
)

with st.expander("Extrait – Harmonisation Usagers et création de l'ID unique", expanded=False):
    st.code(
        '''
// 2012–2018 : renommage et ajout de colonnes de sécurité
#"renom col secu" = Table.RenameColumns(#"Type modifié",{{"secu", "secu1"}}),
#"ajout col secu2" = Table.AddColumn(#"renom col secu", "secu2", each null),
#"ajout col secu3" = Table.AddColumn(#"ajout col secu2", "secu3", each null),

// Ajout des identifiants techniques
#"ajout col id_vehicule" = Table.AddColumn(#"ajout col secu3", "id_vehicule", each null),
#"ajout col id_usager" = Table.AddColumn(#"ajout col id_vehicule", "id_usager", each null),

// Requête finale 2012–2022 : combinaison et renommage
#"Requête ajoutée" = Table.Combine({#"Colonne de tables développée1", #"usagers 2012-2018", #"usagers 2019-2020"}),
#"Colonnes renommées" = Table.RenameColumns(
    #"Requête ajoutée",
    {{"Num_Acc", "Accident_Id"}, {"an_nais", "an_naissance"}}
),

// Filtre des Accident_Id nuls
#"Accidents Non Nuls Filtrés" = Table.SelectRows(#"Colonnes renommées", each [Accident_Id] <> null),

// Création d'un identifiant d'usager unique
#"ID Unique Ajouté" = Table.AddColumn(
    #"Accidents Non Nuls Filtrés", "Usager_ID_Unique",
    each Text.From([Accident_Id]) & "_" & Text.From([id_vehicule]) & "_" & Text.From([place]),
    type text
)
        ''',
        language="m",
    )

st.markdown(
    """
    Cette table unifiée **`usagers 2012-2022`** devient ensuite la base de la dimension **D_Usager**
    et sert de support aux indicateurs de gravité, d’âge ou encore d’implication dans les accidents mortels
    (calculés ensuite en DAX).
    """
)

st.markdown("---")

# =========================================
# 5. Table Véhicules : cohérence des identifiants et des codes
# =========================================
st.header("3.5. Table Véhicules : cohérence des identifiants et des codes véhicules")

st.markdown(
    """
    La table **Véhicules** recense tous les véhicules impliqués dans les accidents,
    avec leurs caractéristiques principales (catégorie, manœuvre, sens de circulation…).

    Deux blocs sont distingués :
    - `vehicules 2012-2018` : absence de `id_vehicule`, champ `motor` non renseigné ;
    - `vehicules 2012-2022` : intégration des années 2019–2022 et combinaison globale.

    Principales transformations :
    - ajout de `id_vehicule` et `motor` en **null** sur les années anciennes pour aligner la structure ;
    - typage homogène des colonnes numériques (`senc`, `catv`, `obs`, `obsm`, `choc`, `manv`, `motor`, `occutc`) ;
    - fusion des périodes via `Table.Combine` dans la requête `vehicules 2012-2022`.
    """
)

with st.expander("Extrait – Alignement Véhicules et fusion 2012–2022", expanded=False):
    st.code(
        '''
// 2012–2018 : ajout des colonnes manquantes
#"Personnalisée ajoutée" = Table.AddColumn(#"Colonnes renommées", "id_vehicule", each null),
#"Personnalisée ajoutée1" = Table.AddColumn(#"Personnalisée ajoutée", "motor", each null),

// 2019–2022 : requête de base
#"Type modifié" = Table.TransformColumnTypes(
    #"Colonne de tables développée1",
    {{"Num_Acc", type text}, {"id_vehicule", type text}, {"num_veh", type text},
     {"senc", Int64.Type}, {"catv", Int64.Type}, {"obs", Int64.Type},
     {"obsm", Int64.Type}, {"choc", Int64.Type}, {"manv", Int64.Type},
     {"motor", Int64.Type}, {"occutc", Int64.Type}}
),

// Fusion et harmonisation finale
#"Colonnes renommées" = Table.RenameColumns(#"Type modifié",{{"Num_Acc", "Accident_Id"}}),
#"Requête ajoutée" = Table.Combine({#"Colonnes renommées", #"vehicules 2012-2018"}),
#"Type modifié1" = Table.TransformColumnTypes(
    #"Requête ajoutée",
    {{"senc", Int64.Type}, {"catv", Int64.Type}, {"obs", Int64.Type},
     {"obsm", Int64.Type}, {"choc", Int64.Type}, {"manv", Int64.Type},
     {"motor", Int64.Type}, {"occutc", Int64.Type}}
)
        ''',
        language="m",
    )

st.markdown("---")


# =========================================
# 6. Dimension temps : construction de Dim_Temps à partir de la table de faits
# =========================================
st.header("3.6. Dimension temps : construction de `Dim_Temps`")

st.markdown(
    """
    Pour analyser finement les accidents dans le temps, une **table de dimension temporelle**
    dédiée est construite : **`Dim_Temps`**.

    Plutôt que d’utiliser directement le champ `DateHeure` de la table de faits, la dimension temps :
    - centralise les **attributs de date et de temps** (année, mois, jour de semaine, heure…) ;
    - permet de définir des **hiérarchies de dates** (Année → Mois → Jour → Heure) ;
    - offre des **ordres de tri logiques** (numéro de mois, numéro de jour de semaine) ;
    - facilite la création de mesures DAX temporelles (tendances, comparaisons interannuelles, périodes de la journée).

    Points de vigilance :
    - s’assurer que la dimension couvre bien **toutes les dates/heures présentes** dans la table de faits ;
    - gérer correctement le **tri** (mois dans l’ordre chronologique, jours de la semaine du lundi au dimanche) ;
    - conserver une **clé stable** (`Date_Heure_Minute_Source`) reliée à la table de faits.
    """
)

st.markdown(
    """
    La dimension `Dim_Temps` est construite directement à partir des valeurs distinctes
    de `DateHeure` dans la table `caracteristiques 2012-2022`, puis enrichie avec des attributs
    de date et de temps.
    """
)

with st.expander("Extrait – Requête Power Query de la table Dim_Temps", expanded=False):
    st.code(
        '''
let
    // 1. Source : table de faits
    SourceTable = #"caracteristiques 2012-2022",
    // Colonne de date-heure complète
    DateTimeColumnName = "DateHeure", 

    // 2. Extraction des valeurs Date/Heure uniques
    UniqueDateTimes = Table.Distinct(SourceTable, {DateTimeColumnName}),
    
    // 3. Renommage de la colonne comme clé de dimension
    RenamedDateKey = Table.RenameColumns(
        UniqueDateTimes,
        {{DateTimeColumnName, "Date_Heure_Minute_Source"}}
    ),
    
    // 4. Ajout des attributs de date
    #"Ajout de l'Année (AA)" = Table.AddColumn(
        RenamedDateKey, "An_AA",
        each Number.Mod(Date.Year([Date_Heure_Minute_Source]), 100),
        type number
    ),

    #"Ajout Nom Mois" = Table.AddColumn(
        #"Ajout de l'Année (AA)", "Nom_Mois",
        each Date.MonthName([Date_Heure_Minute_Source], "fr-FR"),
        type text
    ),

    #"Ajout Num Mois" = Table.AddColumn(
        #"Ajout Nom Mois", "Mois_Numero",
        each Date.Month([Date_Heure_Minute_Source]),
        type number
    ),

    #"Ajout Num Jour" = Table.AddColumn(
        #"Ajout Num Mois", "Jour_Semaine_Numero",
        each 
            let 
                dayOfWeekZeroBased = Date.DayOfWeek([Date_Heure_Minute_Source], Day.Monday)
            in 
                dayOfWeekZeroBased + 1,
        type number
    ),

    // 5. Attributs de temps (heure, période de journée, format H:mm)
    #"Ajout de l'Heure" = Table.AddColumn(
        #"Ajout Num Jour", "Heure",
        each Time.Hour([Date_Heure_Minute_Source]),
        type number
    ),

    #"Ajout du Jour de la Semaine" = Table.AddColumn(
        #"Ajout de l'Heure", "Jour_Semaine",
        each Date.DayOfWeekName([Date_Heure_Minute_Source], "fr-FR"),
        type text
    ),

    #"Ajout de la Période" = Table.AddColumn(
        #"Ajout du Jour de la Semaine", "Periode_Journee",
        each 
            let h = [Heure] in
                if h < 6 then "Nuit"
                else if h < 12 then "Matin"
                else if h < 18 then "Après-midi"
                else "Soir",
        type text
    ),

    #"Ajout du format H:mm" = Table.AddColumn(
        #"Ajout de la Période", "Heure_Minute_Format",
        each 
            Text.PadStart(Text.From([Heure]), 2, "0") & ":" &
            Text.PadStart(Text.From(Time.Minute([Date_Heure_Minute_Source])), 2, "0"),
        type text
    ),

    // 6. Tri et sélection des colonnes
    #"Trier les lignes" = Table.Sort(
        #"Ajout du format H:mm",
        {{"Date_Heure_Minute_Source", Order.Ascending}}
    ),

    Output = Table.SelectColumns(
        #"Trier les lignes",
        {
            "Date_Heure_Minute_Source",
            "An_AA",
            "Nom_Mois",
            "Mois_Numero",
            "Jour_Semaine_Numero",
            "Jour_Semaine",
            "Periode_Journee",
            "Heure_Minute_Format",
            "Heure"
        }
    )
in
    Output
        ''',
        language="m",
    )

st.markdown(
    """
    Cette dimension est ensuite reliée à la table de faits via la colonne
    **`Date_Heure_Minute_Source` ↔ `DateHeure`**, ce qui permet de construire des
    hiérarchies temporelles et de piloter les analyses à différents niveaux de granularité
    (année, mois, jour, heure, période de la journée).
    """
)

# =========================================
# 7. Tables de dimensions métiers : normalisation des codes
# =========================================
st.header("3.7. Tables de dimensions métiers : normalisation des codes")

st.markdown(
    """
    En complément de la table de faits **Caractéristiques** et de la dimension temporelle **Dim_Temps**,
    le modèle repose sur un ensemble de **tables de dimensions métiers**.

    Ces dimensions ont plusieurs objectifs :

    - **traduire les codes bruts** (numériques ou alphabétiques) en libellés explicites ;
    - **stabiliser les référentiels** indépendamment des fichiers annuels ;
    - **faciliter la création de hiérarchies et d’ordres d’affichage** (ex. âge, catégories de véhicules) ;
    - permettre des **regroupements analytiques** (familles de véhicules, tranches d’âge, types de conditions météo, etc.).

    La plupart de ces tables sont construites directement dans Power Query, soit par :
    - **tables de correspondance codées en dur** (`#table(...)`),
    - soit par **génération programmée** de valeurs (ex. dimension âge),
    - soit par **ajout de colonnes d’analyse et de tri** (ex. regroupement des catégories de véhicules).
    """
)

# -----------------------------
# 7.1. Dimensions de codes simples (lookups)
# -----------------------------
st.subheader("3.7.1. Dimensions de codes simples (lookups)")

st.markdown(
    """
    Un premier groupe de dimensions correspond à des **listes de codes stables**, directement issus
    de la documentation officielle :

    - **Environnement & conditions de circulation**
      - `Dim_luminosite` (id_lum → lum_libelle)  
      - `Dim_meteo` (id_atm → atm_libelle)  
      - `Dim_surface` (id_surf → surf_libelle)  
      - `Dim_circulation` (id_circ → circ_libelle)  
      - `Dim_situation` (id_situ → situ_libelle)  

    - **Infrastructure & géométrie**
      - `Dim_categorie_route` (id_catr → catr_libelle)  
      - `Dim_profil_route` (id_prof → prof_libelle)  
      - `Dim_lacet_route` (id_plan → plan_libelle)  
      - `Dim_infra` (id_infra → infra_libelle)  

    - **Choc & obstacles**
      - `Dim_collision` (id_col → col_libelle)  
      - `Dim_choc` (id_choc → choc_libelle)  
      - `Dim_obstacle_fixe` (id_obs → obs_libelle)  
      - `Dim_obstacle_mobile` (id_obsm → obsm_libelle)  

    Dans ces cas, la logique est toujours la même :
    - création d’une petite table de codes via `#table(...)` ;
    - typage explicite des colonnes (`Int64.Type` pour l’ID, `text` pour le libellé) ;
    - utilisation de ces IDs comme **clés étrangères** dans les tables Lieux, Véhicules ou Usagers.
    """
)

with st.expander("Exemple – Dimension simple à partir d'une table de codes (Dim_luminosite)", expanded=False):
    st.code(
        '''
let
  Codes = #table(
    {"id_lum","lum_libelle"},
    {
      {1,"Plein jour"},
      {2,"Crépuscule ou aube"},
      {3,"Nuit sans éclairage public"},
      {4,"Nuit avec éclairage public non allumé"},
      {5,"Nuit avec éclairage public allumé"}
    }
  ),
  Typed = Table.TransformColumnTypes(
      Codes,
      {{"id_lum", Int64.Type}, {"lum_libelle", type text}}
  )
in
  Typed
        ''',
        language="m",
    )

st.markdown(
    """
    Ce modèle est répliqué pour les dimensions :
    `Dim_meteo`, `Dim_surface`, `Dim_circulation`, `Dim_infra`, `Dim_collision`, `Dim_choc`,
    `Dim_obstacle_fixe`, `Dim_obstacle_mobile`, etc.
    """
)

# -----------------------------
# 7.2. Dimensions orientées "usagers" et sécurité
# -----------------------------
st.subheader("3.7.2. Dimensions usagers & sécurité")

st.markdown(
    """
    Un second groupe de dimensions concerne les **usagers**, leur profil et leur exposition au risque :

    - `Dim_categorie_usager` : conducteur / passager / piéton (`id_catu`, `catu_libelle`)  
    - `Dim_sexe` : masculin / féminin (`id_sexe`, `sexe_libelle`)  
    - `Dim_gravite` : indemne, blessé, tué (`id_grav`, `grav_libelle` + tri sur `id_grav`)  
    - **Piétons** :
        - `Dim_action_pieton` (`Dim_action_pieton`)  
        - `Dim_localisation_pieton` (`Dim_localisation_pieton`)  
        - `Dim_etat_pieton` (`Dim_etat_pieton`)  
    - `Dim_trajet` : type de déplacement (domicile–travail, loisirs, etc.)

    Ces dimensions permettent :
    - de **documenter les codes** utilisés dans la table `usagers 2012-2022` ;
    - de **poser les bases des indicateurs de sécurité** (accidents mortels, profils à risque, etc.) ;
    - de créer des **vues spécifiques sur les piétons** (action, localisation, état).
    """
)

with st.expander("Exemple – Table de dimension piéton (Dim_action_pieton)", expanded=False):
    st.code(
        '''
let
  Codes = #table(
    {"id_actp","actp_libelle"},
    {
      {"-1","Non renseigné"},
      {"0","Non renseigné ou sans objet"},
      {"1","Se déplaçant – sens véhicule heurtant"},
      {"2","Se déplaçant – sens inverse du véhicule"},
      {"3","Traversant"},
      {"4","Masqué"},
      {"5","Jouant – courant"},
      {"6","Avec animal"},
      {"9","Autre"},
      {"A","Monte/descend du véhicule"},
      {"B","Inconnue"}
    }
  ),
  Typed = Table.TransformColumnTypes(
      Codes,
      {{"id_actp", type text}, {"actp_libelle", type text}}
  )
in
  Typed
        ''',
        language="m",
    )

st.markdown(
    """
    Certaines de ces dimensions sont également utilisées par les **mesures DAX** du modèle,
    par exemple pour identifier les **conducteurs impliqués dans des accidents mortels**
    (utilisation conjointe de `Dim_gravite` et des colonnes `place`, `C_Conducteur_implique_Acc_Mortel`).
    """
)

# -----------------------------
# 7.3. Dimensions véhicules et regroupements analytiques
# -----------------------------
st.subheader("3.7.3. Dimensions véhicules et regroupements analytiques")

st.markdown(
    """
    Les données véhicules sont enrichies par plusieurs dimensions :

    - `Dim_categorie_vehicule` : reprend le code officiel (`id_catv`) et son libellé (`catv_libelle`) ;
    - `Dim_motorisation` : type de motorisation (thermique, hybride, électrique, etc.) ;
    - `Dim_sens_circulation` : sens des repères de circulation (PK/PR).

    La dimension **`Dim_categorie_vehicule`** intègre également des colonnes **d’analyse** :

    - `Catégorie_Analyse_Vehicule` : regroupe les libellés détaillés en grandes familles (VT, PL, TC, Cyclo, etc.) ;
    - `Ordre_Catégorie_Analyse_Vehicule` : fournit l’ordre de tri logique de ces familles.

    Cela permet :
    - de **simplifier les visuels** (moins de catégories) ;
    - de **contrôler l’ordre d’affichage** dans les graphiques ;
    - de rester compatbile avec le **codage officiel** des fichiers bruts.
    """
)

with st.expander("Exemple – Regroupement analytique dans Dim_categorie_vehicule", expanded=False):
    st.code(
        '''
// DAX – Catégorie d'analyse véhicule
Catégorie_Analyse_Vehicule =
VAR Libelle = 'Dim_categorie_vehicule'[catv_libelle]
RETURN
SWITCH(
    Libelle,
    -- VT (Véhicules de Tourisme)
    "Véhicule léger seul", "VT",
    "Voiturette", "VT",

    -- VU (Véhicules Utilitaires Légers)
    "Véhicule utilitaire", "VU",

    -- PL (Poids Lourds)
    "Poids lourd 3,5–7,5T", "PL",
    ">7,5T", "PL",
    "Tracteur routier + semi-remorque", "PL",

    -- TC (Transports en Commun)
    "Autobus", "TC",
    "Autocar", "TC",
    "Tramway", "TC",
    "Train", "TC",

    -- Cyclo
    "Cyclomoteur <50cm3", "Cyclo",
    "Scooter <50cm3", "Cyclo",

    -- Moto
    "Moto ≤125cm3", "Moto Légère",
    "Moto >125cm3", "Moto Lourde",

    -- Vélo / EDP / autres
    "Bicyclette", "Vélo / EDP",
    "EDP sans moteur", "Vélo / EDP",
    "Engin déplacement personnel motorisé", "Vélo / EDP",
    "VAE", "Autres",
    "Tracteur agricole", "Autres",
    "Autre véhicule", "Autres",

    BLANK(), "Autres",
    "Autres"
)
        ''',
        language="DAX",
    )

with st.expander("Exemple – Ordre d'affichage des catégories de véhicules", expanded=False):
    st.code(
        '''
Ordre_Catégorie_Analyse_Vehicule =
SWITCH(
    'Dim_categorie_vehicule'[Catégorie_Analyse_Vehicule],
    "Vélo / EDP", 1,
    "Cyclo", 2,
    "Moto Légère", 3,
    "Moto Lourde", 4,
    "VT", 5,
    "VU", 6,
    "PL", 7,
    "TC", 8,
    "Autre", 9,
    10
)
        ''',
        language="DAX",
    )

st.markdown(
    """
    Ce type de structuration est directement exploité dans les visuels (barres, cartes, matrices),
    en utilisant `Catégorie_Analyse_Vehicule` comme axe et `Ordre_Catégorie_Analyse_Vehicule`
    comme colonne de tri.
    """
)

# -----------------------------
# 7.4. Dimension âge : génération et tranches
# -----------------------------
st.subheader("3.7.4. Dimension âge : génération de valeurs et tranches d'analyse")

st.markdown(
    """
    Pour l’analyse par âge, une dimension dédiée **`Dim_age`** est construite de manière
    **générée** plutôt que saisie à la main :

    - création d’une liste d’âges de **0 à 100 ans** ;
    - affectation d’une **tranche d’âge** (`Tranche_Age`) ;
    - ajout d’une **colonne d’ordre** (`Ordre_Tranche_Age`) pour garantir le tri logique.

    Cette table est reliée à la table `usagers 2012-2022` via la mesure d’âge calculée,
    et permet de produire des analyses agrégées par **classes d’âge cohérentes**.
    """
)

with st.expander("Extrait – Construction de Dim_age en Power Query", expanded=False):
    st.code(
        '''
let
    // 1. Liste des âges de 0 à 100
    Source = List.Numbers(0, 101),

    // 2. Conversion en table
    #"Converti en table" = Table.FromList(
        Source,
        Splitter.SplitByNothing(),
        {"Age"},
        null,
        ExtraValues.Error
    ),

    #"Type changé" = Table.TransformColumnTypes(
        #"Converti en table",
        {{"Age", Int64.Type}}
    ),

    // 3. Tranche d'âge
    #"Tranche d'âge ajoutée" = Table.AddColumn(
        #"Type changé",
        "Tranche_Age",
        each 
            if [Age] < 18 then "0-17 ans"
            else if [Age] <= 24 then "18-24 ans"
            else if [Age] <= 34 then "25-34 ans"
            else if [Age] <= 49 then "35-49 ans"
            else if [Age] <= 64 then "50-64 ans"
            else "65 ans et +",
        type text
    ),

    // 4. Ordre de tri
    #"Ordre Tranche d'âge ajouté" = Table.AddColumn(
        #"Tranche d'âge ajoutée",
        "Ordre_Tranche_Age",
        each 
            if [Tranche_Age] = "0-17 ans" then 1
            else if [Tranche_Age] = "18-24 ans" then 2
            else if [Tranche_Age] = "25-34 ans" then 3
            else if [Tranche_Age] = "35-49 ans" then 4
            else if [Tranche_Age] = "50-64 ans" then 5
            else if [Tranche_Age] = "65 ans et +" then 6
            else 99,
        Int64.Type
    )
in
    #"Ordre Tranche d'âge ajouté"
        ''',
        language="m",
    )

st.markdown(
    """
    Associée aux mesures DAX d’âge (par exemple `Age_Accident`), `Dim_age` devient un support
    standard pour toutes les analyses démographiques du rapport.
    """
)

st.markdown("---")

st.info(
    """
    Au total, l’ensemble des tables `Dim_*` matérialise les référentiels métiers utilisés dans les fichiers bruts
    et dans la documentation ONISR, tout en offrant :

    - des **libellés lisibles** pour les utilisateurs finaux ;
    - des **ordres de tri contrôlés** dans les visuels ;
    - la possibilité de définir des **regroupements analytiques** (tranches d’âge, familles de véhicules…) ;
    - une meilleure **stabilité du modèle** en cas d’ajout de nouvelles années de données.
    """
)
# =========================================
# 6. Synthèse : de la donnée brute au modèle en flocon
# =========================================
st.header("3.8. Synthèse")

st.markdown(
    """
    Les transformations décrites dans cette étape permettent de passer d’un ensemble de
    **fichiers CSV hétérogènes** à un **jeu de données unifié et cohérent** sur 2012–2022.

    En résumé :
    - chaque entité principale (*Caractéristiques, Lieux, Usagers, Véhicules*) dispose d’une requête
      **unifiée 2012–2022** ;
    - les différences de formats et de structures identifiées en analyse exploratoire ont été
      **traitées explicitement** dans Power Query (heures, départements, coordonnées GPS, colonnes manquantes, types…) ;
    - les tables obtenues sont directement exploitables pour construire le **modèle en flocon** et
      les **dimensions dérivées** (codes → libellés).

    La prochaine section pourra s’appuyer sur ces tables transformées pour :
    - définir les **KPI métier** (mortalité, gravité, exposition, etc.) ;
    - mettre en place les **mesures DAX** et les axes d’analyse utilisés dans le rapport Power BI.
    """
)

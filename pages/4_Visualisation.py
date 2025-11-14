import streamlit as st

# ============================
# Page : Visualisation & KPI
# ============================

st.title("Visualisation & KPI métier (rapport Power BI)")

st.markdown(
    """
Cette page décrit la **stratégie de visualisation** adoptée dans Power BI pour analyser
les accidents corporels de la route :

- la définition des **KPI métier** (mortalité, gravité, exposition, etc.) ;
- la mise en place des **mesures DAX** centralisées dans la table `'0. Mesures'` ;
- l’organisation des **axes d’analyse** au sein des différentes pages du rapport.
    """
)

st.divider()

# ======================================
# 1. Stratégie globale & structure
# ======================================
st.header("4.1. Stratégie globale d’analyse et structure du rapport")

st.markdown(
    """
L’objectif de la couche de visualisation est de couvrir l’ensemble des grandes questions
métier liées à l’accidentalité routière, tout en restant **lisible** et **actionnable**.

La stratégie repose sur plusieurs **axes d’analyse** complémentaires :
- **Volume & exposition** : combien d’accidents, de victimes, sur quelles années ?
- **Gravité & mortalité** : quelle sévérité (tués, hospitalisés, blessés légers) ?
- **Temporalité** : quand surviennent les accidents (heure, jour, mois, année) ?
- **Localisation & environnement** : où et dans quelles conditions (route, météo, luminosité) ?
- **Profil des usagers** : qui est impliqué (âge, sexe, rôle conducteur/passager/piéton) ?
- **Circonstances** : dans quel contexte (catégorie de véhicule, manœuvre, intersection, trajet, type de circulation) ?
    """
)

st.subheader("Organisation en pages thématiques")

st.markdown(
    """
Chaque page du rapport Power BI correspond à un **axe** :

1. **Page “Général”**  
   Vue d’ensemble nationale : volumes, mortalité, gravité, tendances et concentration des accidents.

2. **Page “Temporalité”**  
   Analyse détaillée des profils temporels (heure, jour, mois, saisonnalité).

3. **Page “Localisation & environnement”**  
   Impact de l’agglomération, de la catégorie de route, de l’infrastructure, de la météo, de la surface et de la luminosité.

4. **Page “Usagers”**  
   Profil des usagers impliqués et des victimes : rôle, âge, sexe, exposition des conducteurs dans les accidents mortels.

5. **Page “Circonstances”**  
   Types de véhicules, manœuvres, intersections, type de trajet et contexte de circulation.

Sur **chaque page**, un filtre sur l’**année** (dimension `Dim_Temps`) permet de piloter l’analyse
sur l’ensemble de la période ou sur un millésime donné.
    """
)

st.divider()

# ======================================
# 2. Mesures DAX & table '0. Mesures'
# ======================================
st.header("4.2. Table de Mesures et KPI métier")

st.markdown(
    """
Toutes les mesures DAX sont centralisées dans une table dédiée **`'0. Mesures'`**.
Il s’agit d’une table technique qui sert de **référentiel unique** pour les indicateurs utilisés dans les visuels.

Cette approche présente plusieurs avantages :
- meilleure **lisibilité** du modèle (toutes les mesures au même endroit) ;
- **réutilisation** facilitée des indicateurs entre pages ;
- séparation claire entre **données brutes** (tables de faits / dimensions)
  et **logique métier** (mesures).
    """
)

st.subheader("4.2.1 Indicateurs de volume et d’exposition")

st.markdown(
    """
Ces mesures décrivent le **niveau d’exposition** et le volume d’accidents / victimes :

- **`Nb_Accidents`**  
  Nombre d’accidents distincts (DISTINCTCOUNT de `Accident_Id` dans `'caracteristiques 2012-2022'`).

- **`Nb_Tues`**  
  Nombre de victimes avec gravité = 2 (tués) dans la table `'usagers 2012-2022'`.

- **`Nb_blesses_hospitalises`**  
  Nombre de victimes avec gravité = 3 (blessés hospitalisés).

- **`Nb_Accidents_Mortels`**  
  Nombre d’accidents comportant au moins un usager tué (gravité = 2).

- **`Nb_Conducteurs_impliques_Accident_Mortel`**  
  Nombre de conducteurs (place = 1) impliqués dans un accident mortel.

- **`Nb_Total_Usagers`**  
  Nombre total d’usagers distincts (toutes gravités confondues).
    """
)

with st.expander("Exemple DAX – Nb_Accidents & Nb_Tues", expanded=False):
    st.code(
        """
Nb_Accidents =
DISTINCTCOUNT ( 'caracteristiques 2012-2022'[Accident_Id] )

Nb_Tues =
CALCULATE (
    COUNTROWS ( 'usagers 2012-2022' ),
    'usagers 2012-2022'[grav] = 2
)
        """,
        language="DAX",
    )

st.subheader("4.2.2 Gravité, mortalité et exposition")

st.markdown(
    """
Ces KPI synthétisent la **sévérité** de l’accidentalité :

- **`Indice_Gravité`**  
  Indice agrégé = (tués + blessés hospitalisés) / nombre d’accidents × 100.

- **`Taux_Mortalite`**  
  Proportion d’accidents avec au moins un décès, mesurée via le nombre de tués
  rapporté au nombre total d’accidents (en %).

- **`Taux_Hors_Agglo`**  
  Proportion d’accidents survenant **hors agglomération** (`agg = 1`).

- **`Nb_Accidents_par_Route`**  
  Nombre d’accidents par catégorie de route (`catr`), utilisé dans les visuels
  de la page “Localisation & environnement”.
    """
)

with st.expander("Exemple DAX – Indice_Gravité & Taux_Mortalite", expanded=False):
    st.code(
        """
Indice_Gravité =
DIVIDE (
    [Nb_Tues] + [Nb_blesses_hospitalises],
    [Nb_Accidents],
    0
) * 100

Taux_Mortalite =
DIVIDE (
    [Nb_Tues],
    [Nb_Accidents],
    0
) * 100
        """,
        language="DAX",
    )

st.subheader("4.2.3 Tendances annuelles et variation moyenne")

st.markdown(
    """
Les mesures de **variation annuelle** sont construites selon deux scénarios :

- **Une seule année sélectionnée** :  
  on calcule la variation **N vs N-1** (ex. 2022 vs 2021).

- **Plusieurs années sélectionnées** :  
  on calcule une **Variation Annuelle Moyenne (VAM)** sur la période : """)
st.latex(r""" \left( \frac{Fin}{Début} \right)^{\frac{1}{N}} - 1 """)
 
st.markdown("""
Les mesures suivantes suivent ce schéma :

- **`Variation_Annuelle_accidents`**  
  Variation annuelle du nombre d’accidents.

- **`Variation_Annuelle_Deces`**  
  Variation annuelle des accidents mortels (gravité = 2).

- **`Variation_Annuelle_Hospitalisations`**  
  Variation annuelle des accidents avec blessés hospitalisés (gravité = 3).

- **`Variation_Annuelle_Taux_Mortalite`**  
  Variation annuelle du taux de mortalité.

- **`Variation_Annuelle_Indice_Gravite`**  
  Variation annuelle de l’indice de gravité.
    """
)

with st.expander("Exemple DAX – Variation_Annuelle_accidents (N vs N-1 ou VAM)", expanded=False):
    st.code(
        """
Variation_Annuelle_accidents =
VAR AnneeCourante = SELECTEDVALUE ( Dim_Temps[An_AA] )

-- Scénario 1 : une seule année sélectionnée (A vs A-1)
VAR CalculA_A_Moins_1 =
    VAR NbAccidentsAnneeCourante = [Nb_Accidents]
    VAR NbAccidentsAnneePrecedente =
        CALCULATE (
            [Nb_Accidents],
            FILTER ( ALL ( Dim_Temps[An_AA] ), Dim_Temps[An_AA] = AnneeCourante - 1 )
        )
    RETURN
        DIVIDE (
            NbAccidentsAnneeCourante - NbAccidentsAnneePrecedente,
            NbAccidentsAnneePrecedente,
            BLANK ()
        )

-- Scénario 2 : plusieurs années sélectionnées (VAM)
VAR CalculMoyenne =
    VAR AnneeMin = CALCULATE ( MIN ( Dim_Temps[An_AA] ), ALLSELECTED ( Dim_Temps[An_AA] ) )
    VAR AnneeMax = CALCULATE ( MAX ( Dim_Temps[An_AA] ), ALLSELECTED ( Dim_Temps[An_AA] ) )
    VAR TotalPeriodes = AnneeMax - AnneeMin
    RETURN
        IF (
            TotalPeriodes <= 0,
            BLANK (),
            VAR NbAccidentsFin =
                CALCULATE (
                    [Nb_Accidents],
                    FILTER ( ALL ( Dim_Temps[An_AA] ), Dim_Temps[An_AA] = AnneeMax )
                )
            VAR NbAccidentsDebut =
                CALCULATE (
                    [Nb_Accidents],
                    FILTER ( ALL ( Dim_Temps[An_AA] ), Dim_Temps[An_AA] = AnneeMin )
                )
            RETURN
                POWER (
                    DIVIDE ( NbAccidentsFin, NbAccidentsDebut, 0 ),
                    DIVIDE ( 1, TotalPeriodes, 0 )
                ) - 1
        )

VAR ResultatFinal =
    IF (
        HASONEVALUE ( Dim_Temps[An_AA] ),
        CalculA_A_Moins_1,
        CalculMoyenne
    )

RETURN
    IF (
        ISBLANK ( ResultatFinal ),
        BLANK (),
        IF (
            ResultatFinal >= 0,
            "+" & FORMAT ( ResultatFinal, "0.00%" ),
            FORMAT ( ResultatFinal, "0.00%" )
        )
    )
        """,
        language="DAX",
    )

st.subheader("4.2.4 Classement, Top 5 et évolution des départements")

st.markdown(
    """
Pour analyser l’**hétérogénéité territoriale**, plusieurs mesures sont dédiées
aux **classements par département** :

- **`Classement_Accidents`**  
  Rang du département en fonction du nombre d’accidents, via `RANKX`
  sur la colonne `dep`.

- **`Classement_Accidents_Annee_Precedente`**  
  Rang du même département l’année précédente (A-1), utilisé pour comparer les rangs.

- **`Variation_Classement`**  
  Symbole ↑ / ↓ / → indiquant la progression, la régression ou la stabilité
  par rapport à l’année précédente.

- **`'Nb Accidents Top 5'`**  
  Nombre total d’accidents concentrés dans les **5 départements les plus accidentogènes**,
  utilisé pour calculer la part du Top 5 dans le total.
    """
)

with st.expander("Exemple DAX – Classement & Top 5", expanded=False):
    st.code(
        """
Classement_Accidents =
RANKX (
    ALL ( 'caracteristiques 2012-2022'[dep] ),
    [Nb_Accidents],
    ,
    DESC,
    DENSE
)

Variation_Classement =
VAR ClassementActuel = [Classement_Accidents]
VAR ClassementPrecedent = [Classement_Accidents_Annee_Precedente]
VAR Difference = ClassementPrecedent - ClassementActuel
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( ClassementPrecedent ), BLANK (),
        Difference > 0, "↑",
        Difference < 0, "↓",
        "→"
    )

'Nb Accidents Top 5' =
SUMX (
    TOPN (
        5,
        SUMMARIZE (
            'caracteristiques 2012-2022',
            'caracteristiques 2012-2022'[dep],
            "Nb Accidents", [Nb_Accidents]
        ),
        [Nb Accidents],
        DESC
    ),
    [Nb Accidents]
)
        """,
        language="DAX",
    )

st.divider()

# ======================================
# 3. Présentation des pages du rapport
# ======================================
st.header("4.3. Présentation des pages du rapport Power BI")

st.markdown(
    """
Les sections suivantes décrivent, pour chaque page, les **grands objectifs** et les
**principaux visuels**.  

Les détails techniques des KPI sont portés par les mesures DAX décrites ci-dessus ;  
ici, on se concentre sur la **lecture métier** de chaque page.

    """
)

# ---------- Page Général ----------
st.subheader("4.3.1 Page “Général” – Vue d’ensemble nationale")

st.markdown(
    """
**Objectif :** fournir une synthèse rapide de la situation nationale sur la période sélectionnée.

Principaux éléments :
- cartes de **KPI globaux** : nombre d’accidents, nombre de décès, nombre d’hospitalisations,
  taux de mortalité, indice de gravité ;
- pour chaque KPI : affichage de la **variation N-1** ou de la **VAM** si toutes les années sont sélectionnées ;
- histogramme **Top 5 départements** les plus accidentogènes, avec une flèche de tendance
  (↑ / ↓ / →) issue de la mesure `Variation_Classement` ;
- indicateur de **concentration** : part des accidents du Top 5 par rapport au total ;
- carte par **région** : répartition spatiale des accidents ;
- courbe temporelle sur 10 ans : évolution du nombre d’accidents, des hospitalisations et des décès.
    """
)

st.image("images/page_general.png", caption="Page Général du rapport Power BI", use_container_width =True)


# ---------- Page Temporalité ----------
st.subheader("4.3.2 Page “Temporalité” – Quand surviennent les accidents ?")

st.markdown(
    """
**Objectif :** comprendre les **profils temporels** de l’accidentalité.

Principaux éléments :
- rappel des indicateurs clés : accidents, taux de mortalité, indice de gravité ;
- courbe de répartition par **heure de la journée** (profil horaire) ;
- courbe de répartition par **jour de la semaine** ;
- courbe de répartition par **mois** (saisonnalité) ;
- camembert de **gravité** (répartition des niveaux de gravité) ;
- heatmap croisant **jour de la semaine** et **période de la journée** (Nuit / Matin / Après-midi / Soir),
  pour visualiser les plages horaires les plus à risque.
    """
)

st.image("images/page_temporalite.png", caption="Page Général du rapport Power BI", use_container_width =True)

# ---------- Page Localisation & environnement ----------
st.subheader("4.3.3 Page “Localisation & environnement” – Où et dans quelles conditions ?")

st.markdown(
    """
**Objectif :** analyser l’impact du **contexte géographique** et des **conditions extérieures**.

Principaux éléments :
- filtre sur la **gravité** pour cibler, par exemple, les accidents mortels ;
- camembert **Agglomération / Hors agglomération** (dimension `Dim_agglomeration`) ;
- histogrammes :
  - par **catégorie de route** (autoroute, nationale, départementale, etc.) ;
  - par **type d’infrastructure** (tunnel, pont, échangeur, carrefour aménagé, etc.) ;
  - par **conditions météo** (pluie, neige, vent, brouillard, etc.) ;
  - par **état de la surface** (mouillée, verglacée, enneigée, etc.) ;
- treemap de **luminosité** (plein jour, nuit avec / sans éclairage public, crépuscule…).

Ces visuels s’appuient principalement sur les dimensions :
`Dim_categorie_route`, `Dim_infra`, `Dim_meteo`, `Dim_surface`, `Dim_luminosite`
et `Dim_agglomeration`.
    """
)

st.image("images/page_localisation_et_environnement.png", caption="Page Général du rapport Power BI", use_container_width =True)

# ---------- Page Usagers ----------
st.subheader("4.3.4 Page “Usagers” – Profil des personnes impliquées")

st.markdown(
    """
**Objectif :** caractériser les **usagers** et **victimes** des accidents.

Principaux éléments :
- filtre sur la **gravité** (par exemple, se concentrer sur les tués ou hospitalisés) ;
- treemap par **type d’usager** : conducteur, passager, piéton (`Dim_categorie_usager`) ;
- camemberts :
  - usagers par **tranche d’âge** (dimension `Dim_age`) ;
  - usagers par **genre** (`Dim_sexe`) ;
  - conducteurs par **tranche d’âge** ;
  - conducteurs par **genre** ;
- histogramme des **conducteurs impliqués dans un accident mortel**,
  ventilé par **tranche d’âge** et **genre**.

Cela permet d’identifier les **profils à risque** et de cibler les actions de prévention.
    """
)

st.image("images/page_usagers.png", caption="Page Général du rapport Power BI", use_container_width =True)

# ---------- Page Circonstances ----------
st.subheader("4.3.5 Page “Circonstances” – Comment surviennent les accidents ?")

st.markdown(
    """
**Objectif :** décrire les **scénarios d’accidents** et les contextes de survenue.

Principaux éléments :
- filtre sur la **gravité** ;
- tableau ou visuel détaillant les accidents par **Catégorie_Analyse_Vehicule**
  (ex. VT, VU, PL, TC, 2-roues, vélo/EDP…), construite à partir de `Dim_categorie_vehicule` ;
- histogrammes :
  - par **manœuvre** au moment de l’accident (`Dim_manoeuvre`) ;
  - par **type d’intersection** (`Dim_intersection`) ;
- camemberts :
  - par **trajet** (domicile–travail, domicile–école, loisirs, etc. – `Dim_trajet`) ;
  - par **type de circulation** (`Dim_circulation` : sens unique, bidirectionnelle, chaussées séparées…).

Cette page permet d’illustrer les **situations typiques** d’accident
et d’alimenter les plans d’action ciblés (infrastructures, contrôles, communication).
    """
)

st.image("images/page_circonstances.png", caption="Page Général du rapport Power BI", use_container_width =True)

st.divider()

st.info(
    "La stratégie de visualisation mise en place permet de transformer les données du modèle en flocon en indicateurs opérationnels, offrant une compréhension globale et actionnable de l’accidentalité routière."

)

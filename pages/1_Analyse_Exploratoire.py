import streamlit as st
import os
import re
import csv
from collections import defaultdict
import sys
from io import StringIO

# --- 1. FONCTIONS UTILITAIRES (inchangées) ---
def lire_premiere_ligne_et_config(chemin_fichier):
    """Lit la 1e ligne d'un CSV en testant plusieurs encodages et séparateurs."""
    encodings = ['utf-8', 'ISO-8859-1']
    separators = [';', ',', '\t']
    for encoding in encodings:
        try:
            with open(chemin_fichier, 'r', encoding=encoding) as f:
                sample = f.read(1024)
                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=separators)
                    f.seek(0)
                    reader = csv.reader(f, dialect)
                    header = next(reader)
                    return header, encoding, dialect.delimiter
                except csv.Error:
                    f.seek(0)
                    for sep in separators:
                        try:
                            reader = csv.reader(f, delimiter=sep)
                            header = next(reader)
                            return header, encoding, sep
                        except Exception:
                            continue
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Impossible de lire le fichier {chemin_fichier}.")

def extraire_annee(nom_fichier):
    """Extrait la première occurrence d'une année 4 chiffres (ex: 2012) dans le nom de fichier."""
    match = re.search(r'(\d{4})', nom_fichier)
    return int(match.group(1)) if match else None

# --- 2. FONCTION PRINCIPALE D'ANALYSE (inchangée) ---
def analyser_et_synthetiser_structures(data_raw_path, file_prefixes, annees_attendues, folder_name_map=None):
    """
    Parcourt un dossier par type et analyse la structure des fichiers CSV par année.
    """
    annees_attendues = set(annees_attendues)
    folder_name_map = folder_name_map or {}

    prefix_to_folder = {}
    for pref in file_prefixes:
        folder = folder_name_map.get(pref, folder_name_map.get(pref.rstrip('-'), pref.rstrip('-')))
        file_prefix = pref if pref.endswith('-') else pref + '-'
        prefix_to_folder[file_prefix] = folder

    structures = defaultdict(lambda: defaultdict(dict))

    for file_prefix, folder in prefix_to_folder.items():
        folder_path = os.path.join(data_raw_path, folder)
        if not os.path.isdir(folder_path):
            print(f"[WARN] Dossier absent pour le type '{file_prefix}': '{folder_path}'. Passe à la suite.")
            continue

        try:
            fichiers = os.listdir(folder_path)
        except Exception as e:
            print(f"[ERROR] Impossible de lister '{folder_path}': {e}")
            continue

        for fichier in fichiers:
            if not fichier.startswith(file_prefix):
                continue
            annee = extraire_annee(fichier)
            if not annee or annee not in annees_attendues:
                continue

            chemin_fichier = os.path.join(folder_path, fichier)
            try:
                colonnes, encodage, separateur = lire_premiere_ligne_et_config(chemin_fichier)
                structures[file_prefix][annee]['colonnes'] = colonnes
                structures[file_prefix][annee]['encodage'] = encodage
                structures[file_prefix][annee]['separateur'] = separateur
            except Exception as e:
                print(f"[ERROR] Lecture impossible '{chemin_fichier}': {e}")

    print("\n" + "="*60)
    print("### RAPPORT DE SYNTHÈSE DES STRUCTURES PAR GROUPES D'ANNÉES ###")
    print("="*60)

    for prefix in sorted(prefix_to_folder.keys()):
        if not structures[prefix]:
            print(f"\n--- Aucun fichier trouvé pour le préfixe '{prefix}' ---")
            continue

        print(f"\n--- Fichiers '{prefix}' (dossier: '{prefix_to_folder[prefix]}') ---")
        similar_structures = defaultdict(list)

        for annee, info in sorted(structures[prefix].items()):
            structure_key = tuple(info['colonnes'])
            similar_structures[structure_key].append(annee)

        for key, annees_list in similar_structures.items():
            annees_str = f"{min(annees_list)} à {max(annees_list)}" if len(annees_list) > 1 else str(annees_list[0])
            info_exemple = structures[prefix][annees_list[0]]
            print(f"\n✅ Années {annees_str}")
            print(f"  Encodage : {info_exemple['encodage']}")
            print(f"  Séparateur : '{info_exemple['separateur']}'")
            print(f"  Nombre de colonnes : {len(key)}")
            print(f"  Colonnes : {', '.join(key)}")

    print("\n" + "="*60)
    print("### COMPARAISON DÉTAILLÉE DES COLONNES PAR ANNÉE ###")
    print("="*60)

    for prefix in sorted(prefix_to_folder.keys()):
        if not structures[prefix]:
            continue

        print(f"\n--- Fichiers '{prefix}' (dossier: '{prefix_to_folder[prefix]}') ---")
        annees = sorted(structures[prefix].keys())

        for i in range(len(annees) - 1):
            annee1, annee2 = annees[i], annees[i + 1]
            colonnes_annee1 = set(structures[prefix][annee1]['colonnes'])
            colonnes_annee2 = set(structures[prefix][annee2]['colonnes'])

            colonnes_ajoutees = sorted(list(colonnes_annee2 - colonnes_annee1))
            colonnes_supprimees = sorted(list(colonnes_annee1 - colonnes_annee2))

            if colonnes_ajoutees or colonnes_supprimees:
                print(f"\n⚠️ Entre {annee1} et {annee2} :")
                if colonnes_ajoutees:
                    print(f"  ➕ Colonnes ajoutées : {colonnes_ajoutees}")
                if colonnes_supprimees:
                    print(f"  ➖ Colonnes supprimées : {colonnes_supprimees}")
            else:
                print(f"\n✅ Entre {annee1} et {annee2} : Aucune différence.")

# --- 3. WRAPPER STREAMLIT ---
def run_analysis_and_capture_output(data_raw_path, file_prefixes, annees_attendues, folder_name_map=None):
    old_stdout = sys.stdout
    redirected_output = StringIO()
    sys.stdout = redirected_output

    try:
        analyser_et_synthetiser_structures(data_raw_path, file_prefixes, annees_attendues, folder_name_map)
    except Exception as e:
        print("\n" + "="*60)
        print("### ERREUR LORS DE L'EXÉCUTION DE L'ANALYSE ###")
        print("="*60)
        print("Le script a échoué. Vérifiez que le dossier 'data' contient bien les sous-dossiers.")
        print(f"Détail de l'erreur : {e}")

    sys.stdout = old_stdout
    return redirected_output.getvalue()

# --- 4. CONTENU DE LA PAGE STREAMLIT : ETAPE 1 / EDA ---

st.title("Étape 1 – Exploration des données brutes")
st.subheader("Découverte et compréhension de la donnée")
st.markdown("---")

# Paramètres de ton script d’analyse
data_raw_path = "data"
file_prefixes = ["caracteristiques", "usagers", "lieux", "vehicules", "immat"]
annees_attendues = range(2012, 2023)
folder_name_map = {
    "caracteristiques": "caracteristiques",
    "immat": "immat",
    "vehicules": "vehicules",
    "usagers": "usagers",
    "lieux": "lieux",
}

# 1.1. Source des données
st.header("1.1. Source des données")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(
        """
        Les données analysées proviennent de la plateforme officielle d’open data 
        **[data.gouv.fr](https://www.data.gouv.fr)**.  
        Il s’agit du *« Fichier des accidents corporels de la circulation routière »* publié annuellement 
        par le gouvernement français.

        - **Période couverte dans ce projet :** de **2012 à 2022**  
        - **Format des fichiers :** CSV  
        - **Granularité principale :** l’**accident** identifié par `Num_Acc`  
        - **Organisation :** pour chaque année, 5 tables distinctes :
            - `caracteristiques`
            - `lieux`
            - `vehicules`
            - `usagers`
            - `immat` (immatriculations)
        """
    )

with col2:
    st.info(
        """
        **Documentation**  
        Les jeux de données sont accompagnés de **fichiers PDF de documentation** 
        décrivant :
        - les définitions des variables,  
        - les codes et modalités,  
        - les évolutions du périmètre dans le temps.
        """
    )

st.markdown("---")

# 1.2. Téléchargement, renommage et contrôles
st.header("1.2. Téléchargement, renommage et contrôles de complétude")

st.markdown(
    """
    Les fichiers bruts récupérés sur data.gouv.fr présentent des **noms hétérogènes** 
    selon les années.  
    Pour faciliter l’industrialisation du pipeline ETL, tous les fichiers ont été **renommés**
    suivant un **pattern homogène** :

    - `caracteristiques-AAAA.csv`  
    - `lieux-AAAA.csv`  
    - `usagers-AAAA.csv`  
    - `vehicules-AAAA.csv`  
    - `vehicules-immatricules-baac-AAAA.csv` (mappé ensuite sur `immat-AAAA.csv`)

    Un premier script (notebook Étape 1) vérifie que **toutes les années disposent bien des 5 fichiers attendus** :
    """
)

with st.expander("🧾 Extrait de code – Contrôle des fichiers attendus", expanded=True):
    st.code(
        """# Chemin vers le dossier contenant les fichiers bruts
data_raw_path = "data RAW"

# Liste des préfixes de fichiers attendus
file_prefixes = [
    "immat-",
    "vehicules-",
    "usagers-",
    "lieux-",
    "caracteristiques-",
]

# Années attendues
annees_attendues = list(range(2012, 2022))
""",
        language="python",
    )

st.success(
    """
    **Résultat du contrôle :**

    1. Tous les fichiers pour le type `immat-` sont présents.  
    2. Tous les fichiers pour le type `vehicules-` sont présents.  
    3. Tous les fichiers pour le type `usagers-` sont présents.  
    4. Tous les fichiers pour le type `lieux-` sont présents.  
    5. Tous les fichiers pour le type `caracteristiques-` sont présents.
    """
)

st.markdown("---")

# 1.3. Structure des fichiers et clés de jointure
st.header("1.3. Structure des fichiers et clés de jointure")

st.markdown(
    """
    Les données sont réparties en **5 tables principales** :

    1. **Caractéristiques** : informations générales sur l'accident  
       *(date / heure, météo, luminosité, gravité, coordonnées GPS…)*  
    2. **Véhicules** : détails sur les véhicules impliqués  
       *(type, catégorie, obstacles, point de choc, manœuvre…)*  
    3. **Usagers** : caractéristiques des personnes impliquées  
       *(âge, sexe, type d’usager, gravité des blessures, équipements de sécurité…)*  
    4. **Lieux** : contexte routier et géographique  
       *(type de route, régime de circulation, état de la chaussée, etc.)*  
    5. **Immatriculations** : véhicules immatriculés impliqués dans les accidents.

    **Clés de jointure principales :**

    - `Num_Acc` : identifiant unique de l'accident, présent dans les 4 tables principales  
    - `id_vehicule` / `Num_Veh` : permettent de relier **véhicules** et **usagers**
    """
)

# 1.4. Variables importantes
st.header("1.4. Variables importantes pour l’analyse")

tab_caract, tab_lieux, tab_vehicules, tab_usagers = st.tabs(
    ["Caractéristiques", "Lieux", "Véhicules", "Usagers"]
)

with tab_caract:
    st.markdown(
        """
        **Fichier `caracteristiques`**

        - `Num_Acc` : identifiant de l'accident  
        - `jour`, `mois`, `an`, `hrmn` : date et heure de l'accident  
        - `lum` : conditions d'éclairage (jour, nuit, éclairé ou non)  
        - `atm` : conditions atmosphériques (pluie, brouillard, neige, etc.)  
        - `col` : type de collision  
        - `lat`, `long` : coordonnées GPS (quand disponibles)
        """
    )

with tab_lieux:
    st.markdown(
        """
        **Fichier `lieux`**

        - `catr` : catégorie de route (autoroute, nationale, départementale, etc.)  
        - `voie`, `v1`, `v2` : numéro / indice de la route  
        - `circ` : régime de circulation (sens unique, bidirectionnel, etc.)  
        - `surf` : état de la surface (sèche, mouillée, enneigée, etc.)
        """
    )

with tab_vehicules:
    st.markdown(
        """
        **Fichier `vehicules`**

        - `catv` : catégorie du véhicule (VL, PL, 2RM, etc.)  
        - `obs`, `obsm` : obstacles heurtés (fixes ou mobiles)  
        - `choc` : point de choc initial  
        - `manv` : manœuvre avant l’accident
        """
    )

with tab_usagers:
    st.markdown(
        """
        **Fichier `usagers`**

        - `catu` : catégorie d'usager (conducteur, passager, piéton)  
        - `grav` : gravité des blessures (indemne, blessé léger, hospitalisé, tué)  
        - `secu1`, `secu2`, `secu3` : équipements de sécurité utilisés  
        """
    )

st.markdown("---")

# 1.5. Variations de schémas par type de fichier
st.header("1.5. Évolution des schémas (2012–2022)")

st.markdown(
    """
    Les schémas des fichiers ont **évolué au cours de la décennie**, ce qui impacte 
    directement la **phase d’uniformisation** dans le pipeline ETL.
    """
)

with st.expander("📂 Fichiers `caracteristiques`"):
    st.markdown(
        """
        - **2012–2018**  
          - Encodage : `ISO-8859-1`  
          - Séparateur : `,`  
          - 16 colonnes, dont `gps`  
        - **2019–2021**  
          - Encodage : `UTF-8`  
          - Séparateur : `;`  
          - Colonne `gps` supprimée → 15 colonnes  
        - **2022**  
          - `Num_Acc` est remplacé par `Accident_Id`
        """
    )

with st.expander("📂 Fichiers `usagers`"):
    st.markdown(
        """
        - **2012–2018** :  
          - 12 colonnes  
          - Encodage `UTF-8`, séparateur `,`  
        - **2019–2020** :  
          - Séparateur `;`  
          - Colonne `secu` remplacée par `secu1`, `secu2`, `secu3`  
          - Ajout de `id_vehicule` → 15 colonnes  
        - **2021–2022** :  
          - Ajout de `id_usager` → 16 colonnes
        """
    )

with st.expander("📂 Fichiers `lieux`"):
    st.markdown(
        """
        - **2012–2018** :  
          - 18 colonnes, encodage `UTF-8`, séparateur `,`  
        - **2019–2022** :  
          - Séparateur `;`  
          - Colonne `env1` supprimée, remplacée par `vma` (vitesse maximale autorisée)
        """
    )

with st.expander("📂 Fichiers `vehicules`"):
    st.markdown(
        """
        - **2012–2018** :  
          - 9 colonnes, séparateur `,`  
        - **2019–2022** :  
          - Séparateur `;`  
          - Ajout de `id_vehicule` et `motor` → 11 colonnes
        """
    )

st.info(
    """
    Ces évolutions justifient l’écriture d’un **script d’analyse de schéma** 
    (cf. section 1.8) pour détecter automatiquement les différences d’une année à l’autre.
    """
)

st.markdown("---")

# 1.6. Points d’attention pour l’ETL
st.header("1.6. Points d’attention identifiés")

st.markdown(
    """
    Plusieurs **risques et contraintes** ont été mis en évidence :

    - **Uniformisation des schémas** :  
      gérer les changements d’encodage, de séparateur, et les colonnes ajoutées/supprimées.

    - **Anonymisation** :  
      certaines données (ex : identifiants précis de véhicule) sont occultées pour la vie privée.

    - **Évolution des définitions** :  
      de nouvelles variables apparaissent à partir de 2019, certaines notions (sécurité, véhicule) évoluent.

    - **Géolocalisation** :  
      toutes les lignes n’ont pas des coordonnées GPS exploitables, mais la **commune** est toujours renseignée.

    - **Qualité des données** :  
      présence de valeurs manquantes, erreurs de saisie, formats non standardisés.
    """
)

st.markdown("---")

# 1.7. Nettoyage et traitements envisagés
st.header("1.7. Nettoyage & traitements à appliquer")

col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        **Vérifications théoriques après fusion :**

        - Valeurs manquantes (`lat`, `long`, `age`, etc.)  
        - Incohérences (doublons, heures > 24h, dates invalides)  
        - Formats hétérogènes de date/heure (JJ/MM/AAAA, AAAA-MM-JJ, HHMM, HH:MM)  
        """
    )

with col2:
    st.markdown(
        """
        **Traitements envisagés :**

        - Suppression des doublons en se basant sur `Num_Acc`  
        - Imputation (moyenne/médiane/valeurs par défaut selon le contexte)  
        - Standardisation des formats en ISO (`YYYY-MM-DD`, `HH:MM:SS`)  
        - Vérification de la cohérence des coordonnées GPS (France métropolitaine)
        """
    )

st.markdown("---")

# 1.8. Script et résultats d’analyse de schéma
st.subheader("1.8. Script Python d’analyse des schémas (Étape 1)")

python_code_etape2 = """python_code_etape2 = import os
import re
import csv
from collections import defaultdict

# --------------------------
# Utilitaires
# --------------------------

def lire_premiere_ligne_et_config(chemin_fichier):
    \"\"\"Lit la 1e ligne d'un CSV en testant plusieurs encodages et séparateurs.
    Retourne (header_list, encoding, delimiter).
    \"\"\"
    encodings = ['utf-8', 'ISO-8859-1']
    separators = [';', ',', '\\t']  # Séparateurs courants à tester

    for encoding in encodings:
        try:
            with open(chemin_fichier, 'r', encoding=encoding) as f:
                sample = f.read(1024)

                try:
                    # Tentative de détection automatique du séparateur
                    dialect = csv.Sniffer().sniff(sample, delimiters=separators)
                    f.seek(0)
                    reader = csv.reader(f, dialect)
                    header = next(reader)
                    return header, encoding, dialect.delimiter

                except csv.Error:
                    # Si la détection échoue, on teste manuellement chaque séparateur
                    f.seek(0)
                    for sep in separators:
                        try:
                            reader = csv.reader(f, delimiter=sep)
                            header = next(reader)
                            return header, encoding, sep
                        except Exception:
                            continue

        except UnicodeDecodeError:
            # On essaye l'encodage suivant si celui-ci ne fonctionne pas
            continue

    raise ValueError(f\"Impossible de lire le fichier {chemin_fichier} avec les encodages et séparateurs testés.\")


def extraire_annee(nom_fichier):
    \"\"\"Extrait la première occurrence d'une année 4 chiffres (ex: 2012) dans le nom de fichier.\"\"\"
    match = re.search(r'(\\d{4})', nom_fichier)
    return int(match.group(1)) if match else None


# --------------------------
# Fonction principale
# --------------------------

def analyser_et_synthetiser_structures(data_raw_path, file_prefixes, annees_attendues, folder_name_map=None):
    \"\"\"Parcourt un dossier par type et analyse la structure des fichiers CSV par année.

    - data_raw_path : chemin vers le dossier contenant les sous-dossiers par type
    - file_prefixes : liste de préfixes (ex: ['caracteristiques', 'usagers']) ou préfixes complets ('immat-')
    - annees_attendues : itérable d'années (ex: range(2012, 2023))
    - folder_name_map : dict optionnel mappant une clé (prefix court) -> nom de dossier
    \"\"\"

    # Normalisations
    annees_attendues = set(annees_attendues)
    folder_name_map = folder_name_map or {}

    # Construire mapping préfixe_attendu (ex: 'immat-') -> dossier (ex: 'immat')
    prefix_to_folder = {}
    for pref in file_prefixes:
        # Déterminer le nom de dossier (fallback sur pref si non mappé)
        folder = folder_name_map.get(pref, folder_name_map.get(pref.rstrip('-'), pref.rstrip('-')))
        # S'assurer que le préfixe de fichier se termine par '-'
        file_prefix = pref if pref.endswith('-') else pref + '-'
        prefix_to_folder[file_prefix] = folder

    # Structures collectées: structures[file_prefix][annee] = {colonnes, encodage, separateur}
    structures = defaultdict(lambda: defaultdict(dict))

    # Parcourir chaque préfixe / dossier
    for file_prefix, folder in prefix_to_folder.items():
        folder_path = os.path.join(data_raw_path, folder)

        if not os.path.isdir(folder_path):
            print(f\"[WARN] Dossier absent pour le type '{file_prefix}': '{folder_path}'. Passez à la suite.\")
            continue

        try:
            fichiers = os.listdir(folder_path)
        except Exception as e:
            print(f\"[ERROR] Impossible de lister '{folder_path}': {e}\")
            continue

        for fichier in fichiers:
            if not fichier.startswith(file_prefix):
                continue

            annee = extraire_annee(fichier)
            if not annee or annee not in annees_attendues:
                continue

            chemin_fichier = os.path.join(folder_path, fichier)

            try:
                colonnes, encodage, separateur = lire_premiere_ligne_et_config(chemin_fichier)
                structures[file_prefix][annee]['colonnes'] = colonnes
                structures[file_prefix][annee]['encodage'] = encodage
                structures[file_prefix][annee]['separateur'] = separateur

            except Exception as e:
                print(f\"[ERROR] Lecture impossible '{chemin_fichier}': {e}\")

    # --------------------------
    # Synthèse - regroupement par structure
    # --------------------------
    print(\"\\n\" + \"=\" * 60)
    print(\"### RAPPORT DE SYNTHÈSE DES STRUCTURES PAR GROUPES D'ANNÉES ###\")
    print(\"=\" * 60)

    for prefix in sorted(prefix_to_folder.keys()):
        if not structures[prefix]:
            print(f\"\\n--- Aucun fichier trouvé pour le préfixe '{prefix}' ---\")
            continue

        print(f\"\\n--- Fichiers '{prefix}' (dossier: '{prefix_to_folder[prefix]}') ---\")

        # Regrouper les années ayant exactement la même liste de colonnes
        similar_structures = defaultdict(list)
        for annee, info in sorted(structures[prefix].items()):
            structure_key = tuple(info['colonnes'])
            similar_structures[structure_key].append(annee)

        for key, annees_list in similar_structures.items():
            if len(annees_list) > 1:
                annees_str = f\"{min(annees_list)} à {max(annees_list)}\"
            else:
                annees_str = str(annees_list[0])

            info_exemple = structures[prefix][annees_list[0]]

            print(f\"\\n✅ Années {annees_str}\")
            print(f\"  Encodage : {info_exemple['encodage']}\")
            print(f\"  Séparateur : '{info_exemple['separateur']}'\")
            print(f\"  Nombre de colonnes : {len(key)}\")
            print(f\"  Colonnes : {', '.join(key)}\")

    # --------------------------
    # Comparaison détaillée année par année
    # --------------------------
    print(\"\\n\" + \"=\" * 60)
    print(\"### COMPARAISON DÉTAILLÉE DES COLONNES PAR ANNÉE ###\")
    print(\"=\" * 60)

    for prefix in sorted(prefix_to_folder.keys()):
        if not structures[prefix]:
            continue

        print(f\"\\n--- Fichiers '{prefix}' (dossier: '{prefix_to_folder[prefix]}') ---\")
        annees = sorted(structures[prefix].keys())

        for i in range(len(annees) - 1):
            annee1, annee2 = annees[i], annees[i + 1]
            colonnes_annee1 = set(structures[prefix][annee1]['colonnes'])
            colonnes_annee2 = set(structures[prefix][annee2]['colonnes'])

            colonnes_ajoutees = sorted(list(colonnes_annee2 - colonnes_annee1))
            colonnes_supprimees = sorted(list(colonnes_annee1 - colonnes_annee2))

            if colonnes_ajoutees or colonnes_supprimees:
                print(f\"\\n⚠️ Entre {annee1} et {annee2} :\")
                if colonnes_ajoutees:
                    print(f\"  ➕ Colonnes ajoutées : {colonnes_ajoutees}\")
                if colonnes_supprimees:
                    print(f\"  ➖ Colonnes supprimées : {colonnes_supprimees}\")
            else:
                print(f\"\\n✅ Entre {annee1} et {annee2} : Aucune différence.\")


if __name__ == '__main__':
    # Exemple d'utilisation en mode script
    data_raw_path = 'data RAW'
    file_prefixes = ['immat-', 'vehicules-', 'usagers-', 'lieux-', 'caracteristiques-']
    annees_attendues = list(range(2012, 2023))

    analyser_et_synthetiser_structures(
        data_raw_path=data_raw_path,
        file_prefixes=file_prefixes,
        annees_attendues=annees_attendues,
        folder_name_map=None
    )
"""


with st.expander("Voir le code Python complet pour l'analyse des schémas", expanded=False):
    st.text_area(
        label="Script Python d'analyse des schémas :",
        value=python_code_etape2,
        height=400,
    )
    st.caption(
        "Ce script parcourt les fichiers, détecte l'encodage et le séparateur, "
        "et compare la structure des colonnes année par année."
    )

st.subheader("Résultats de l'analyse automatique des schémas")

st.warning(
    "**Note** : Le script ci-dessus lit les fichiers dans le dossier `data` "
    "de l'environnement pour produire le rapport."
)

if st.button("Afficher le rapport de synthèse des structures"):
    with st.spinner("Analyse en cours..."):
        rapport_resultat = run_analysis_and_capture_output(
            data_raw_path,
            file_prefixes,
            annees_attendues,
            folder_name_map,
        )

    st.text_area(
        label="Synthèse des changements de colonnes (2012–2022)",
        value=rapport_resultat,
        height=600,
    )
    st.success("Analyse terminée. Les incohérences de schéma sont listées ci-dessus.")

st.markdown("---")

# 1.9. Conclusion de l’étape 1 & transition
st.header("1.9. Conclusion de l’étape 1 et prochaines étapes")

st.markdown(
    """
    Cette première étape d’exploration a permis de :

    - Identifier précisément la **source des données** (data.gouv.fr)  
    - Télécharger et organiser les fichiers des **10 dernières années complètes**  
    - Analyser la **structure des tables** et leurs **évolutions de schéma**  
    - Mettre en évidence plusieurs **problèmes de qualité** et de **cohérence** à traiter  
    - Définir les **axes de nettoyage et d’uniformisation** pour l’ETL

    La prochaine étape consiste à passer à la **modélisation des données** :
    - Concevoir un **modèle relationnel** (3NF / dénormalisé)  
    - Préparer un **schéma en étoile** pour le futur Data Warehouse, qui servira de base au Dashboard.
    """
)

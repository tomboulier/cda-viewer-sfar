# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Projet « CDA viewer SFAR ». Fichier de bootstrap pour [[Claude Code]]. Donne le
contexte minimal pour reprendre le projet et l'étendre.

## Contexte

Projet exploratoire, mené dans le cadre du **groupe numérique de la SFAR**, pour
appréhender concrètement le format **HL7 CDA R2 niveau 3** utilisé par le
CI-SIS, cadre d'interopérabilité des SI de santé français édité par l'ANS.

Cas d'usage cible à terme : transmission inter-centres de comptes-rendus de
**consultation pré-anesthésique (CPA)** au format CDA, et de **CR d'anesthésie**
(per-op + post-op SSPI). Volets CI-SIS concernés : `ANEST-CR-CPA_2022.01`
(OID `1.2.250.1.213.1.1.1.41`) et `ANEST-CR-ANEST_2022.01`
(OID `1.2.250.1.213.1.1.1.40`).

Première étape **et état actuel du projet** : afficher visuellement un document
CDA via la feuille de style XSLT officielle `CDA-FO.xsl` publiée par l'ANS, afin
de comprendre concrètement la structure et l'apparence des documents.

## Ce qui marche déjà

`cda_to_html.py` applique `CDA-FO.xsl` à un fichier CDA et produit un HTML
autoporteur (CSS embarqué) lisible dans n'importe quel navigateur. Testé sur
les deux exemples canoniques de l'ANS : `ANEST-CR-CPA_2022.01.xml` et
`ANEST-CR-ANEST_2022.01.xml`.

Le code est minimaliste (~50 lignes utiles, lxml comme seule dépendance non
standard). Le seul piège géré est la résolution des chemins relatifs des
dépendances de `CDA-FO.xsl` (`cda_l10n.xml` pour les traductions FR,
`cda_narrativeblock.xml` pour la mise en page des tableaux) via un context
manager `cwd()`.

**Déploiement automatique.** Le workflow `.github/workflows/build.yml`
récupère sparsement la feuille de style ANS, regénère les deux rendus à
chaque push sur `main`, et publie le tout sur GitHub Pages
(`https://tomboulier.github.io/cda-viewer-sfar/`). La landing page
`index.html` liste les rendus disponibles avec une intro pour les collègues
SFAR.

## Pré-requis pour reprendre le projet

```bash
# Cloner le repo officiel ANS qui contient la feuille de style et les exemples
git clone https://github.com/ansforge/interop-outil-cda-testcontenucda3.0-outil-validation-documents-cda ans-cda

# Installer la dépendance unique
pip install lxml

# Tester la transformation
python cda_to_html.py ans-cda/ExemplesCDA/ANEST-CR-CPA_2022.01.xml cpa.html
firefox cpa.html
```

## Arborescence attendue

```
.
├── CLAUDE.md                              ← ce fichier
├── README.md                              ← mode d'emploi utilisateur
├── cda_to_html.py                         ← script de transformation
├── index.html                             ← landing page GitHub Pages
├── .gitignore
├── .github/workflows/build.yml            ← CI qui regénère et déploie
├── dist/                                  ← build local, ignoré par git
└── ans-cda/                               ← repo ANS cloné, NON versionné
    ├── ExemplesCDA/
    │   ├── ANEST-CR-CPA_2022.01.xml       ← exemple canonique ANS (CPA)
    │   └── ANEST-CR-ANEST_2022.01.xml     ← exemple canonique ANS (ANEST)
    ├── FeuilleDeStyle/
    │   ├── CDA-FO.xsl                     ← feuille de style ANS (29637 lignes)
    │   ├── cda_l10n.xml                   ← traductions FR
    │   └── cda_narrativeblock.xml         ← mise en page tables
    └── schematrons/                       ← validation conformité CI-SIS
```

Le dossier `ans-cda/` (~1 Go) est listé dans `.gitignore`. En CI, il est
récupéré en sparse checkout (cf. workflow), seuls `FeuilleDeStyle/` et
`ExemplesCDA/` sont téléchargés.

## Conventions de code

- Python 3.10+, lxml pour XML/XSLT, `pathlib.Path` partout.
- Docstrings sur chaque fonction publique.
- Principes : SOLID, YAGNI, KISS, Clean Code.
- Pas d'over-engineering : le script doit rester court et lisible.

## Pistes d'évolution

**Court terme.** Ajouter une commande de génération PDF/A-1 (préconisation ANS
pour archivage), via WeasyPrint sur le HTML produit. Tester avec d'autres
exemples du repo ANS (synthèse médicale, biologie, vaccination) pour vérifier
la robustesse de la chaîne.

**Moyen terme.** Construire un cas pédagogique CDA complet pour un patient
fictif PARHAF (ex. Annette Tournoux n°00004, mastectomie partielle, ASA II,
allergie pénicilline, Mallampati II) : narratif et XML CDA conforme au volet
CPA, en s'appuyant sur l'exemple canonique de l'ANS comme gabarit. Validation
de conformité avec les schématrons fournis dans `ans-cda/schematrons/`.

**Long terme.** Forker `CDA-FO.xsl` pour produire une feuille de style SFAR
qui mettrait en valeur les éléments d'intérêt anesthésique (ASA, Mallampati,
score Cormack, allergies pertinentes, plan anesthésique) en première lecture,
plutôt que la présentation générique actuelle. Sujet d'ingénierie XSLT
ciblée, à reporter tant que le besoin n'est pas validé par le groupe SFAR.

**Hors périmètre actuel.** Génération de CDA (l'ANS recommande pour l'instant
de produire le CDA depuis le DPI, pas depuis un outil tiers). Migration vers
FHIR (la doctrine ANS 2026 prévoit une transition progressive ; CDA reste
valide pour le DMP et les volets ANEST-CR-*).

## Ressources et références

- **Repo ANS** (feuille de style + exemples + schématrons) : <https://github.com/ansforge/interop-outil-cda-testcontenucda3.0-outil-validation-documents-cda>
- **Volets CI-SIS anesthésie** : <https://esante.gouv.fr/produits-services/ci-sis>
- **Webinaire ANS d'introduction à CDA** (Projectathon 2026) : <https://www.youtube.com/watch?v=5ajLpqh7YPs>
- **Standard HL7 CDA R2 online** : <https://hl7.org/cda/stds/core/2.0.1/>
- **Note de synthèse projet plus large (interopérabilité, Ségur, FHIR, EHDS)** : `synthese-interoperabilite-CPA-SFAR.md`

## Contact ANS

Toute question fonctionnelle ou technique sur le CI-SIS : `cis@esante.gouv.fr`.

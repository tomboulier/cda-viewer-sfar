# Affichage d'un document CDA — mode d'emploi

Transformation d'un document CDA R2 niveau 3 (XML) en HTML rendu visuellement,
via la feuille de style XSLT officielle de l'ANS (`CDA-FO.xsl`).

## Ce que tu trouves dans ce dossier

| Fichier | Description |
|---|---|
| `cda_to_html.py` | Script Python qui applique la XSLT de l'ANS à un CDA |
| `ANEST-CR-CPA_rendu.html` | Rendu de l'exemple CPA officiel de l'ANS, prêt à ouvrir dans Firefox |
| `ANEST-CR-ANEST_rendu.html` | Rendu de l'exemple CR-Anesthésie, idem |

Les deux HTML sont autoporteurs (CSS embarqué) — tu peux les ouvrir directement
dans n'importe quel navigateur, pas besoin de serveur.

## Reproduire la transformation localement

```bash
# 1. Installer la dépendance unique
pip install lxml

# 2. Cloner le repo officiel ANS (qui contient la feuille de style et les exemples)
git clone https://github.com/ansforge/interop-outil-cda-testcontenucda3.0-outil-validation-documents-cda ans-cda

# 3. Lancer la transformation
python cda_to_html.py ans-cda/ExemplesCDA/ANEST-CR-CPA_2022.01.xml cpa.html

# 4. Ouvrir le résultat
firefox cpa.html
```

## Comment ça marche

Un document CDA, c'est du XML. Sa présentation visuelle n'est pas définie dans
le fichier XML lui-même — elle est pilotée par une feuille de style **XSLT**
(eXtensible Stylesheet Language Transformations). La feuille de style décrit
comment transformer chaque élément XML en HTML stylé.

L'ANS publie sa propre feuille de style `CDA-FO.xsl` dans son outil de validation
`testContenuCDA`. Tout système consommateur (DPI, portail patient, etc.) peut
l'utiliser telle quelle, ou écrire la sienne — c'est la liberté du standard.

```
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐
│  CDA R2 N3      │     │              │     │   HTML       │
│  (XML)          │ ──▶ │   XSLT       │ ──▶ │   stylé      │
│                 │     │ (CDA-FO.xsl) │     │              │
└─────────────────┘     └──────────────┘     └──────────────┘
```

La feuille `CDA-FO.xsl` charge deux dépendances (toujours présentes dans le
même dossier `FeuilleDeStyle/` du repo ANS) :

- `cda_l10n.xml` : libellés français pour les éléments structurels
- `cda_narrativeblock.xml` : règles de mise en forme des tableaux narratifs

C'est pour ça que le script change temporairement de répertoire courant avant
d'appliquer la transformation (cf. `cwd()` dans le code).

## Aller plus loin

- Imprimer le rendu en PDF/A-1 (préconisation ANS pour archivage) :
  `weasyprint cpa.html cpa.pdf` (Python) ou via le navigateur (Ctrl+P → Save as PDF).
- Écrire une feuille de style spécifique SFAR : forker `CDA-FO.xsl` et adapter
  les templates des sections anesthésiques (`FR-Examen-physique-detaille-code`,
  `FR-Actes-et-interventions`, etc.).
- Valider la conformité d'un CDA produit : utiliser `testContenuCDA` (interface
  graphique) ou les schématrons fournis dans le même repo `ans-cda/schematrons/`.

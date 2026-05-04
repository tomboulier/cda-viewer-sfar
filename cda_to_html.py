"""Transformation d'un document CDA R2 (XML) en HTML rendu visuellement.

Principe (cf. webinaire ANS du 11/03/2026, atelier d'introduction à CDA) :
un document CDA est un fichier XML dont la présentation visuelle est pilotée
par une feuille de style XSLT. Ce script applique la feuille officielle
CDA-FO.xsl publiée par l'ANS pour produire un HTML lisible par un humain.

Prérequis :
    - Python 3.10+
    - lxml (pip install lxml)
    - Le repo de l'ANS cloné localement :
      git clone https://github.com/ansforge/interop-outil-cda-testcontenucda3.0-outil-validation-documents-cda

Usage :
    python cda_to_html.py <fichier_cda.xml> <fichier_sortie.html>

Exemple :
    python cda_to_html.py ans-cda/ExemplesCDA/ANEST-CR-CPA_2022.01.xml cpa.html
"""

import os
import sys
from contextlib import contextmanager
from pathlib import Path

from lxml import etree

# Emplacement de la feuille de style ANS (à adapter selon ton arborescence)
RACINE_REPO_ANS = Path(__file__).parent / "ans-cda"
DOSSIER_XSL = RACINE_REPO_ANS / "FeuilleDeStyle"
FEUILLE_DE_STYLE = DOSSIER_XSL / "CDA-FO.xsl"


@contextmanager
def cwd(chemin: Path):
    """Change temporairement le répertoire courant.

    La feuille CDA-FO.xsl charge des dépendances par chemins relatifs
    (cda_l10n.xml pour les traductions, cda_narrativeblock.xml pour la mise
    en page des tableaux). lxml résout ces chemins par rapport au CWD,
    on doit donc se positionner dans le dossier de la feuille de style.
    """
    cwd_origine = Path.cwd()
    os.chdir(chemin)
    try:
        yield
    finally:
        os.chdir(cwd_origine)


def transformer_cda_en_html(chemin_cda: Path, chemin_html: Path) -> None:
    """Applique la XSLT de l'ANS à un document CDA pour produire du HTML.

    :param chemin_cda: Document CDA source (XML).
    :param chemin_html: Fichier HTML de sortie.
    :raises FileNotFoundError: Si la feuille de style ANS est introuvable.
    """
    if not FEUILLE_DE_STYLE.exists():
        raise FileNotFoundError(
            f"Feuille de style introuvable : {FEUILLE_DE_STYLE}\n"
            f"Cloner d'abord le repo ANS : git clone "
            f"https://github.com/ansforge/interop-outil-cda-testcontenucda3.0"
            f"-outil-validation-documents-cda {RACINE_REPO_ANS.name}"
        )

    arbre_xml = etree.parse(str(chemin_cda.resolve()))

    with cwd(DOSSIER_XSL):
        arbre_xsl = etree.parse(str(FEUILLE_DE_STYLE.name))
        transformation = etree.XSLT(arbre_xsl)
        resultat = transformation(arbre_xml)

    for entry in transformation.error_log:
        print(f"  [warn] {entry.message}", file=sys.stderr)

    chemin_html.write_bytes(bytes(resultat))
    taille_ko = chemin_html.stat().st_size // 1024
    print(f"OK : {chemin_html} ({taille_ko} Ko)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    transformer_cda_en_html(Path(sys.argv[1]), Path(sys.argv[2]))

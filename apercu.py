"""Prépare la page d'entrée de Streamlit pendant la construction de l'image : langue, titre,
description, aperçu pour les liens partagés et robots.txt."""

import sys
from pathlib import Path

TITRE = "EnergyStock AI"
DESCRIPTION = "Peut-on prévoir une action en bourse sur cinq jours ? Des modèles comparés à la prévision la plus simple."
IMAGE = "https://www.youssouphamarega.com/media/projets/partage/energystock-ai.jpg"
BALISES = f"""<title>{TITRE}</title>
    <meta name="description" content="{DESCRIPTION}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="https://energystock.youssouphamarega.com/" />
    <meta property="og:title" content="{TITRE}" />
    <meta property="og:description" content="{DESCRIPTION}" />
    <meta property="og:image" content="{IMAGE}" />
    <meta name="twitter:card" content="summary_large_image" />"""


def preparer(dossier: Path) -> None:
    page = dossier / "index.html"
    texte = page.read_text(encoding="utf-8")
    for ancien, nouveau in (("<title>Streamlit</title>", BALISES), ('lang="en"', 'lang="fr-CA"')):
        if ancien not in texte:
            sys.exit(f"Introuvable dans la page de Streamlit : {ancien}")
        texte = texte.replace(ancien, nouveau, 1)
    page.write_text(texte, encoding="utf-8")
    (dossier / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")


if __name__ == "__main__":
    import streamlit

    preparer(Path(streamlit.__file__).parent / "static")

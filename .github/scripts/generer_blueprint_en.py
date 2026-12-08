"""Génère le blueprint anglais à partir du blueprint français.

La logique n'existe qu'une fois (dans le fichier français) ; la version
anglaise est obtenue en remplaçant, ligne par ligne, les textes listés dans
traduction_blueprint_en.yaml (texte sans l'indentation, qui est conservée).

Usage :
  python .github/scripts/generer_blueprint_en.py            # écrit le fichier EN
  python .github/scripts/generer_blueprint_en.py --verifier # échoue s'il diffère

Contrôles : chaque entrée de la table doit servir, et le fichier généré ne
doit plus contenir de caractères accentués français (texte non traduit).
Après une modification du blueprint français, ajouter la traduction des
lignes nouvelles ou modifiées dans la table, puis relancer le script.
"""

import re
import sys

import yaml

FICHIER_FR = "blueprint_programmation_rain_pure_vision_esphome.yaml"
FICHIER_EN = "blueprint_rain_pure_vision_esphome_en.yaml"
TABLE = ".github/scripts/traduction_blueprint_en.yaml"
ACCENTS = re.compile(r"[àâäçéèêëîïôöùûüÿœæÀÂÇÉÈÊËÎÏÔÙÛÜŒ«»]")


def generer():
    with open(TABLE, encoding="utf-8") as f:
        entrees = yaml.safe_load(f)
    table = {}
    erreurs = []
    for e in entrees:
        if e["fr"] in table and table[e["fr"]] != e["en"]:
            erreurs.append(f"traduction en double pour : {e['fr']}")
        table[e["fr"]] = e["en"]

    utilisees = set()
    sortie = []
    with open(FICHIER_FR, encoding="utf-8") as f:
        lignes = f.read().split("\n")
    for num, ligne in enumerate(lignes, 1):
        texte = ligne.strip()
        if texte in table:
            utilisees.add(texte)
            indent = ligne[: len(ligne) - len(ligne.lstrip())]
            ligne = indent + table[texte]
        elif ACCENTS.search(ligne):
            erreurs.append(f"ligne {num} non traduite : {texte}")
        sortie.append(ligne)

    for texte in table:
        if texte not in utilisees:
            erreurs.append(f"entrée de la table inutilisée : {texte}")
    return "\n".join(sortie), erreurs


def main():
    contenu, erreurs = generer()
    if erreurs:
        print("\n".join(erreurs))
        sys.exit(1)
    if "--verifier" in sys.argv:
        with open(FICHIER_EN, encoding="utf-8") as f:
            if f.read() != contenu:
                print(f"{FICHIER_EN} n'est pas à jour : lancer "
                      "python .github/scripts/generer_blueprint_en.py")
                sys.exit(1)
        print("Blueprint anglais à jour.")
        return
    with open(FICHIER_EN, "w", encoding="utf-8") as f:
        f.write(contenu)
    print(f"{FICHIER_EN} généré.")


if __name__ == "__main__":
    main()

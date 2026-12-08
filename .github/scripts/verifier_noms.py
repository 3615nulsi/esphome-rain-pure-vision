"""Non-régression des noms d'entités (Home Assistant identifie les entités
par leur nom : un nom changé ou supprimé casse les installations existantes).

Usage : python verifier_noms.py <config_fr.txt> <config_en.txt>
(sorties de `esphome config` pour un appareil en français et en anglais)

Vérifie :
- que chaque clé rain_nom_*, rain_txt_* et rain_unite_* du package existe
  dans langues/en.yaml, et inversement ;
- que les fichiers de référence .github/noms_entites_fr.txt et _en.txt
  correspondent exactement aux noms déclarés dans les substitutions (un nom
  ajouté doit y être ajouté dans la même PR, un nom existant ne doit jamais
  changer) ;
- que chaque nom de référence est bien présent dans la configuration
  générée par ESPHome.
"""

import sys

import yaml

PACKAGE = "rain_pure_vision.yaml"
LANGUE_EN = "langues/en.yaml"
REF_FR = ".github/noms_entites_fr.txt"
REF_EN = ".github/noms_entites_en.txt"


class Tolerant(yaml.SafeLoader):
    pass


Tolerant.add_multi_constructor("!", lambda loader, suffix, node: None)


def substitutions(fichier, prefixes=("rain_nom_",)):
    with open(fichier, encoding="utf-8") as f:
        doc = yaml.load(f, Loader=Tolerant)
    return {k: v for k, v in doc["substitutions"].items() if k.startswith(prefixes)}


def reference(fichier):
    with open(fichier, encoding="utf-8") as f:
        return [ligne.rstrip("\n") for ligne in f if ligne.strip()]


def noms_config(fichier):
    with open(fichier, encoding="utf-8") as f:
        doc = yaml.load(f, Loader=Tolerant)
    noms = set()

    def parcourir(noeud):
        if isinstance(noeud, dict):
            for cle, valeur in noeud.items():
                if cle == "name" and isinstance(valeur, str):
                    noms.add(valeur)
                parcourir(valeur)
        elif isinstance(noeud, list):
            for valeur in noeud:
                parcourir(valeur)

    parcourir(doc)
    return noms


def main():
    erreurs = []
    fr = substitutions(PACKAGE)
    en = {**fr, **substitutions(LANGUE_EN)}
    textes = ("rain_nom_", "rain_txt_", "rain_unite_")
    cles_fr = set(substitutions(PACKAGE, textes))
    cles_en = set(substitutions(LANGUE_EN, textes))
    manquantes = sorted(cles_fr - cles_en)
    en_trop = sorted(cles_en - cles_fr)
    if manquantes:
        erreurs.append(f"{LANGUE_EN} : traduction manquante pour {manquantes}")
    if en_trop:
        erreurs.append(f"{LANGUE_EN} : clés inconnues du package {en_trop}")

    for langue, noms, ref_fichier, config in (
        ("fr", fr, REF_FR, sys.argv[1]),
        ("en", en, REF_EN, sys.argv[2]),
    ):
        ref = reference(ref_fichier)
        declares = set(noms.values())
        for nom in sorted(set(ref) - declares):
            erreurs.append(f"[{langue}] nom de référence modifié ou supprimé : « {nom} »")
        for nom in sorted(declares - set(ref)):
            erreurs.append(f"[{langue}] nouveau nom absent de {ref_fichier} : « {nom} »")
        presents = noms_config(config)
        for nom in ref:
            if nom not in presents:
                erreurs.append(f"[{langue}] « {nom} » absent de la configuration générée")

    if erreurs:
        print("\n".join(erreurs))
        sys.exit(1)
    print(f"Noms OK : {len(fr)} entités, français et anglais, aucun nom modifié.")


if __name__ == "__main__":
    main()

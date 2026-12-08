# Changelog

Les versions du package suivent les releases GitHub (tags `vX.Y.Z`). Le blueprint a sa propre numérotation (`V5.x`, dans son nom).

## v1.4.0 — non publié

- Interrupteur « Connexion au boîtier autorisée » : libère le boîtier pour l'application officielle sans débrancher l'ESP32.
- « État du boîtier » (libellé de l'état interne) et « Fin de la pause » (date).
- Fichier facultatif `actions_api.yaml` : actions Home Assistant `arroser`, `fermer_vanne`, `mettre_en_pause`.

## Blueprint V6.0 — non publié

- Entrées facultatives « Vanne de la zone » + « Durée de la zone » (entités du package v1.3.0+) : elles remplacent les entités zone, durée et boutons, qui deviennent facultatives. L'ouverture et la fermeture passent par la vanne de la zone, et la fermeture ne coupe jamais une autre zone.
- Configuration incomplète signalée par une notification.
- Les automatisations existantes (zone + durée + boutons) continuent de fonctionner sans modification.

## Blueprint V5.7 — non publié

- Nouvelle entrée facultative « Zone en cours d'arrosage » : avec une automatisation par zone, la fin d'un créneau ou une fermeture forcée ne coupe plus l'arrosage d'une autre zone, et l'ouverture est confirmée même si une autre zone arrosait déjà.
- Fin de créneau : rien n'est envoyé si la vanne est déjà fermée ; la fermeture est vérifiée (alerte si la vanne reste ouverte) ; plus d'attente Bluetooth de 2 minutes (le proxy attend et réessaie lui-même).
- Prévisions et contrôles avant / après l'attente Bluetooth regroupés dans une boucle (code dédoublonné) ; refaits seulement s'il a fallu attendre.
- Syntaxe Home Assistant 2025 (`triggers:`, `actions:`) ; version minimale : 2025.4.
- Version anglaise générée automatiquement à partir de la version française.

## v1.3.1 — non publié

- Capteurs entiers (zone en cours, compteurs) affichés sans décimale dans Home Assistant.

## v1.3.0

- Vannes par zone (« Vanne zone 1/2 ») avec une durée par zone.
- Pause fiabilisée : écriture à partir d'une lecture récente, vérification, 3 tentatives ; « Pause active » tient compte de la date de fin.
- Plus d'état « inconnu » toutes les minutes sur les capteurs Bluetooth.
- Capteur de diagnostic « Capteur de pluie (valeur brute) ».
- Corrections diverses (écritures vides, réglages conservés au redémarrage, fuseaux horaires).

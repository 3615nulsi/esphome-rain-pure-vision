🇬🇧 [English version](README.en.md)

# 🌱 Proxy ESPHome pour Rain Pure Vision 2.0 (2 zones)

Intégration [ESPHome](https://esphome.io/) / [Home Assistant](https://www.home-assistant.io/) non officielle pour le boîtier d'irrigation **Rain Pure Vision 2.0 (2 zones)**, piloté en Bluetooth Low Energy (BLE).

Un ESP32 sert de **proxy** : il dialogue en BLE avec le boîtier et expose ses fonctions à Home Assistant via l'API native ESPHome (Wi-Fi). Un **blueprint** Home Assistant est fourni pour programmer les arrosages.

---

## ⚠️ Avertissement

**Je ne suis pas développeur.** Ce projet répond à un besoin personnel et a été construit avec l'aide d'assistants IA, à partir d'une rétro-ingénierie de l'application officielle Rain Vision.

- Il fonctionne **sur mon installation**, mais n'a pas la rigueur d'un projet professionnel.
- Le protocole BLE du boîtier n'est **pas documenté** : tout vient de l'analyse du code de l'application officielle et de tests sur un seul boîtier.

Les retours et contributions sont les bienvenus (voir [Contribuer](#-contribuer)).

---

## ⚡ Connexion BLE exclusive

Le boîtier n'accepte qu'**une seule connexion BLE à la fois** : tant que l'ESP32 y est connecté, l'application officielle ne peut pas s'y connecter. Pour utiliser l'app, désactivez l'interrupteur « Connexion au boîtier autorisée » dans Home Assistant, puis réactivez-le une fois terminé (inutile de débrancher l'ESP32). Les commandes envoyées pendant ce temps échouent après leurs tentatives.

---

## 🔧 Fonctionnalités du proxy

| Fonctionnalité | Détail |
|---|---|
| **Vanne par zone** | Une entité « vanne » par zone (« Vanne zone 1 », « Vanne zone 2 ») : ouvrir lance l'arrosage avec la durée de la zone (« Durée zone 1/2 »), fermer arrête l'arrosage si c'est cette zone qui arrose. L'état suit le boîtier, avec quelques secondes de retard (davantage pendant une coupure Bluetooth) |
| **Arrosage manuel** | Zone et durée au choix (1 à 60 min). Le proxy attend la connexion BLE, **vérifie que la vanne s'est réellement ouverte** sur la bonne zone et réessaie sinon (3 tentatives) |
| **Fermeture de la vanne** | Bouton « stop » général, avec la même vérification |
| **Pause** | Suspend les programmes enregistrés dans le boîtier (1 à 14 jours), avec **confirmation** relue sur le boîtier et nouvelles tentatives si le Bluetooth est coupé. La pause est considérée terminée à sa date de fin |
| **Annulation de pause** | Réactive les programmes du boîtier |
| **État de la vanne** | Ouverte / fermée, d'après les zones réellement actives |
| **Zone en cours / temps restant** | Zone qui arrose et temps restant (en secondes) |
| **Capteur de pluie** | Capteur de pluie du boîtier, si équipé (voir Limitations), et sa valeur brute en diagnostic |
| **Pompe active** | Le cas échéant |
| **Défauts électrovanne** | Circuit ouvert / court-circuit, globalement et par zone |
| **Indicateurs du boîtier** | Mot de passe par défaut, erreur logicielle (FW), erreur matérielle (HW), charge de la batterie, historique plein (zones 1 et 2) |
| **Programmes enregistrés** | Nombre de programmes stockés dans le boîtier, actifs ou désactivés |
| **Sondes ACQUA** | Nombre de sondes détectées (inconnu tant que le boîtier ne l'a pas rafraîchi) |
| **Batterie** | Niveau de batterie du boîtier |
| **Connexion BLE** | État de la connexion au boîtier, et interrupteur pour la libérer au profit de l'application officielle |
| **État du boîtier** | Libellé de l'état interne (délai avant départ, cycle terminé…) |
| **Fin de la pause** | Dernier jour de la pause en cours (AAAA-MM-JJ), ou « Aucune pause » |
| **Heure** | Heure du boîtier resynchronisée à chaque connexion et à chaque synchro NTP |

---

## 🗓️ Blueprint de programmation

Le fichier `blueprint_programmation_rain_pure_vision_esphome.yaml` est un blueprint d'automatisation Home Assistant (HA ≥ 2025.4). Une version anglaise, de logique identique, est fournie : `blueprint_rain_pure_vision_esphome_en.yaml` (générée automatiquement à partir de la version française). À importer via **Paramètres → Automatisations et scènes → Blueprints → Importer un blueprint**, avec l'URL du fichier sur GitHub.

- Arrosage d'une zone pendant les créneaux d'un planning (entrée *Planning* de Home Assistant), vanne fermée en fin de créneau.
- Durée ajustée par un coefficient saisonnier (`input_number` en %).
- Arrosage annulé en cas de : défaut électrique, pause du boîtier, capteur de pluie actif, **pluie tombée récemment** (capteur de cumul, ex. entrée *Statistiques* sur 48 h), **pluie prévue** sur les prochaines heures, sol assez humide.
- Attente du Bluetooth si le boîtier est momentanément injoignable.
- Ouverture et fermeture **vérifiées** sur l'état réel de la vanne, fermeture forcée si elle reste ouverte trop longtemps.
- **Vanne de la zone** (recommandé) : il suffit d'indiquer « Vanne zone N » et « Durée zone N » ; les entités zone, durée et boutons deviennent inutiles, et la fermeture ne coupe jamais une autre zone.
- **Plusieurs zones** : une automatisation par zone. Avec l'entrée facultative « Zone en cours d'arrosage », la fin d'un créneau ou une fermeture forcée ne coupe pas l'arrosage d'une autre zone (la commande de fermeture du boîtier ferme toutes les zones).
- Notifications (démarrage, annulation avec motif, fin, anomalies) via `notify.send_message`.

---

## 🧰 Prérequis

- Un **ESP32** avec Bluetooth (pas d'ESP8266), dédié ou déjà utilisé par un autre appareil ESPHome
- Un boîtier **Rain Pure Vision 2.0, 2 zones**
- [ESPHome](https://esphome.io/), framework `esp-idf` recommandé
- Home Assistant (facultatif pour le proxy seul, nécessaire pour le blueprint)

---

## 🚀 Installation

Toute la logique est dans **`rain_pure_vision.yaml`**, un [package ESPHome](https://esphome.io/components/packages/) téléchargé depuis ce dépôt à la compilation.

### Option A — Appareil ESPHome existant

Ajoutez à sa configuration :

```yaml
substitutions:
  rain_mac: "AA:BB:CC:DD:EE:FF"   # adresse MAC BLE de votre boîtier
  rain_timezone: "Europe/Paris"   # facultatif (valeur par défaut)
  rain_zones: "2"                 # facultatif (valeur par défaut)

packages:
  rain_pure_vision:
    url: https://github.com/3615nulsi/esphome-rain-pure-vision
    ref: main
    files: [rain_pure_vision.yaml]
    refresh: 1d
```

- Si l'appareil est aussi un **proxy Bluetooth** (`bluetooth_proxy:`), ajoutez `max_connections: 4` sous `esp32_ble:` (ESPHome le signale par un avertissement).
- Le package ajoute sa propre horloge SNTP ; elle cohabite sans problème avec `time: homeassistant`.
- Les entités apparaissent dans Home Assistant sous le nom de cet appareil.

### Option B — ESP32 dédié

1. Partez de l'exemple **`proxy_rain_vision_pure.yml`** (il contient déjà le bloc `packages:`).
2. Créez un **`secrets.yaml`** à côté :
   ```yaml
   wifi_ssid: "VotreSSID"
   wifi_password: "VotreMotDePasse"
   ap_fallback_password: "un_mot_de_passe_de_secours"
   api_encryption_key: "votre clé (32 octets en base64)"
   ```
   Le tableau de bord ESPHome peut générer la clé API à la création d'un appareil.
3. Renseignez **`rain_mac`** (et si besoin `rain_timezone`).

### Ensuite

- **Adresse MAC** : trouvable avec une appli de scan BLE (nRF Connect, LightBlue…) ou dans les logs ESPHome.
- **Flashez** l'ESP32, puis ajoutez-le à Home Assistant via l'intégration ESPHome (découverte automatique en général).

### Actions Home Assistant (facultatif)

Sur un appareil qui utilise l'API native ESPHome, ajoutez `actions_api.yaml` dans `files:` pour piloter le boîtier par des actions, sans passer par les réglages et les boutons :

```yaml
    files: [rain_pure_vision.yaml, actions_api.yaml]
```

Actions disponibles (préfixées par le nom de l'appareil, ex. `esphome.proxy_arrosage_arroser`) : `arroser` (zone, minutes), `fermer_vanne`, `mettre_en_pause` (jours, 0 = annuler). Elles sont vérifiées et réessayées comme les boutons. Le fichier ajoute un bloc `api: actions:` : si votre appareil déclare des actions avec l'ancienne clé `services:`, renommez-la en `actions:`.

### Noms des entités en anglais

Les entités sont nommées en français par défaut. Pour des noms en anglais, ajoutez `langues/en.yaml` **après** le package dans `files:` :

```yaml
    files: [rain_pure_vision.yaml, langues/en.yaml]
```

⚠️ Choisissez la langue **dès l'installation** : Home Assistant identifie les entités par leur nom, donc changer de langue plus tard crée de nouvelles entités (les anciennes deviennent indisponibles et les automatisations qui les utilisent sont à refaire). Un nom précis peut aussi être remplacé dans les `substitutions:` de l'appareil (clés `rain_nom_…`, voir le début de `rain_pure_vision.yaml`). Le blueprint fonctionne quelle que soit la langue des entités ; il existe en français et en anglais (voir ci-dessus).

### Mises à jour

Le package est re-téléchargé à la compilation, au plus une fois par jour (`refresh: 1d`). Avec `ref: main`, chaque recompilation récupère la dernière version.

---

## 🔍 Comment ça marche

Le protocole a été reconstitué à partir du code JavaScript de l'application officielle, puis vérifié sur le matériel. Quelques points notables :

- Le boîtier coupe chaque session BLE au bout de **~60 secondes** ; le proxy se reconnecte automatiquement, et les capteurs gardent leur dernière valeur pendant ces coupures (l'état de la connexion est donné par « Connexion BLE au boîtier »).
- L'heure est réécrite dans le boîtier (caractéristique `TIME`) à chaque connexion, pour que les pauses datées fonctionnent.

---

## 🐞 Limitations

- **Testé sur un seul boîtier Rain Pure Vision 2 zones.** Le comportement sur d'autres variantes (plus de zones, autre génération) n'est pas garanti.
- Les indicateurs `STATUS_FLAG` (erreurs, mot de passe par défaut…) sont décodés d'après l'application officielle et n'ont été vérifiés que sur un boîtier 2 zones. 
- **Capteur de pluie** : on ne sait pas encore si l'octet lu signifie « il pleut » ou « un capteur est branché ». Pour aider à trancher, notez la valeur de « Capteur de pluie (valeur brute) » par temps sec, capteur mouillé, puis capteur débranché, et ouvrez une issue.

---

## 🤝 Contribuer

Si vous connaissez ESPHome, le C++ ou le BLE, un regard extérieur est le bienvenu : robustesse, simplification, support d'autres variantes du boîtier…

- **Issues** : joignez les logs ESPHome (niveau `DEBUG`), le modèle exact du boîtier et le comportement observé / attendu.
- **Pull requests** : bienvenues, petites ou grosses, y compris des refactors.

---

## 📄 Licence

[MIT](LICENSE) — libre de réutiliser, modifier et redistribuer.

---

## 🙌 Remerciements

Les communautés [ESPHome](https://esphome.io/) et [Home Assistant](https://www.home-assistant.io/).

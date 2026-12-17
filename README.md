# Projet RACE — Interface de Pilotage Manette Xbox (UDP)

Application PC développée en Python (`pygame`) permettant de lire en temps réel les commandes d'une manette Xbox (joysticks, gâchettes analogiques LT/RT, boutons et croix directionnelle), d'afficher leur état sur une interface télémétrique plein écran et d'envoyer les trames en UDP vers l'ESP32 embarqué sur la voiture.

## Structure du projet

```text
Projet_RACE_Pilote/
├── main.py                  # Application principale (interface graphique + envoi UDP)
├── assets/
│   └── manette_xbox.png     # Visuel néon orange de la manette Xbox
├── archives/                # Versions console antérieures (sauvegarde)
│   ├── manette_udp.py
│   └── manette_udp_2.py
└── README.md                # Guide d'installation et d'utilisation
```

## Installation & Lancement

1. **Prérequis :** Python 3.12 ou 3.13 installé sur Windows.
2. **Installer la dépendance :**
   ```bash
   pip install pygame-ce
   ```
   *(ou `pip install pygame` selon votre version de Python).*
3. **Connecter la manette Xbox** au PC (câble USB ou Bluetooth) et se connecter au réseau Wi-Fi de l'ESP32 (`10.13.219.10`, port `4210`).
4. **Lancer l'application :**
   ```bash
   python main.py
   ```

## Raccourcis clavier
* **`F11`** (ou bouton **FENÊTRÉ / PLEIN ÉCRAN**) : Basculer entre le plein écran et le mode fenêtré.
* **`Échap`** (ou bouton **QUITTER**) : Envoyer une trame d'arrêt neutre à l'ESP32 et fermer proprement l'application.

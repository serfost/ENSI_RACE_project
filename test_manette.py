import pygame
import time

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("Aucune manette Xbox détectée. Vérifiez le câble USB ou le Bluetooth.")
    exit()

manette = pygame.joystick.Joystick(0)
manette.init()
print(f"Connectée : {manette.get_name()}\n")

# Dictionnaire de correspondance des boutons Xbox sous Windows
BOUTONS_XBOX = {
    0: "A",
    1: "B",
    2: "X",
    3: "Y",
    4: "LB",
    5: "RB",
    6: "View (Affichage)",
    7: "Menu",
    8: "Clic Joystick Gauche (L3)",
    9: "Clic Joystick Droit (R3)",
    10: "Bouton Xbox / Partage"
}

try:
    while True:
        for event in pygame.event.get():
            if event.type == pygame.JOYBUTTONDOWN:
                nom = BOUTONS_XBOX.get(event.button, f"Inconnu ({event.button})")
                print(f"[APPUI]  Bouton {nom}")

            elif event.type == pygame.JOYBUTTONUP:
                nom = BOUTONS_XBOX.get(event.button, f"Inconnu ({event.button})")
                print(f"[RELÂCHÉ] Bouton {nom}")

            elif event.type == pygame.JOYAXISMOTION:
                # Joystick gauche (Direction)
                if event.axis == 0 and abs(event.value) > 0.15:
                    print(f"[DIRECTION] Joystick G (X) : {event.value:.2f}")
                elif event.axis == 1 and abs(event.value) > 0.15:
                    print(f"[JOYSTICK G (Y)] : {event.value:.2f}")

                # Joystick droit
                elif event.axis == 2 and abs(event.value) > 0.15:
                    print(f"[JOYSTICK D (X)] : {event.value:.2f}")
                elif event.axis == 3 and abs(event.value) > 0.15:
                    print(f"[JOYSTICK D (Y)] : {event.value:.2f}")

                # Gâchette gauche LT (convertie de [-1, 1] vers [0%, 100%])
                elif event.axis == 4:
                    pourcentage = (event.value + 1) / 2 * 100
                    if pourcentage > 5:
                        print(f"[FREIN / LT] : {pourcentage:.0f}%")

                # Gâchette droite RT (convertie de [-1, 1] vers [0%, 100%])
                elif event.axis == 5:
                    pourcentage = (event.value + 1) / 2 * 100
                    if pourcentage > 5:
                        print(f"[ACCÉLÉRATEUR / RT] : {pourcentage:.0f}%")

            elif event.type == pygame.JOYHATMOTION:
                print(f"[CROIX D-PAD] : {event.value}")

        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nArrêt du script.")
finally:
    pygame.quit()
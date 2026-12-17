import pygame
import socket
import time

# ==========================================
# 1. CONFIGURATION RÉSEAU & TIMING
# ==========================================
ESP_IP = "10.13.219.10"      # IP du Point d'Accès de l'ESP32
ESP_PORT = 4210
INTERVALLE_ENVOI = 0.05     # 0.05s = 20 envois/sec
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# ==========================================
# 2. INITIALISATION MANETTE XBOX
# ==========================================
pygame.init()
pygame.joystick.init()

manette = None

def connecter_manette():
    """Tente de détecter et d'initialiser la première manette disponible."""
    if pygame.joystick.get_count() > 0:
        joy = pygame.joystick.Joystick(0)
        joy.init()
        print(f"\n✅ Manette connectée : {joy.get_name()}")
        return joy
    return None

manette = connecter_manette()
if manette is None:
    print("⏳ En attente d'une manette Xbox (USB ou Bluetooth)...")

def nettoyer(valeur, seuil=0.15):
    return 0.0 if abs(valeur) < seuil else round(valeur, 2)

# ==========================================
# 3. BOUCLE PRINCIPALE (SURVEILLANCE + ENVOI)
# ==========================================
try:
    while True:
        # Met à jour les événements Pygame (y compris branchement/débranchement USB/BT)
        pygame.event.pump()

        # Vérifie si la manette a été déconnectée
        if pygame.joystick.get_count() == 0:
            if manette is not None:
                print("\n\n🚨 [ALERTE] Manette déconnectée ! Arrêt de l'envoi vers l'ESP32.")
                manette = None
            
            # On n'envoie RIEN tant qu'il n'y a pas de manette
            time.sleep(0.5)
            continue

        # Si une manette vient d'être rebranchée ou rallumée
        if manette is None:
            manette = connecter_manette()
            if manette is None:
                time.sleep(0.5)
                continue

        # --- À partir d'ici, la manette est bien connectée ---
        try:
            # Joysticks
            jx_g = nettoyer(manette.get_axis(0))
            jy_g = nettoyer(manette.get_axis(1))
            jx_d = nettoyer(manette.get_axis(2))
            jy_d = nettoyer(manette.get_axis(3))

            # Gâchettes LT et RT (0 à 100%)
            lt = int((manette.get_axis(4) + 1) / 2 * 100)
            rt = int((manette.get_axis(5) + 1) / 2 * 100)
            if lt <= 5: lt = 0
            if rt <= 5: rt = 0

            # Boutons
            btn_a = manette.get_button(0)
            btn_b = manette.get_button(1)
            btn_x = manette.get_button(2)
            btn_y = manette.get_button(3)
            btn_lb = manette.get_button(4)
            btn_rb = manette.get_button(5)

            # Croix directionnelle D-Pad
            hat_x, hat_y = (0, 0)
            if manette.get_numhats() > 0:
                hat_x, hat_y = manette.get_hat(0)

            # Formatage et envoi de la trame
            trame = (
                f"JXG:{jx_g},JYG:{jy_g},JXD:{jx_d},JYD:{jy_d},"
                f"LT:{lt},RT:{rt},"
                f"A:{btn_a},B:{btn_b},X:{btn_x},Y:{btn_y},LB:{btn_lb},RB:{btn_rb},"
                f"HX:{hat_x},HY:{hat_y}"
            )

            sock.sendto(trame.encode('utf-8'), (ESP_IP, ESP_PORT))
            print(f"\r{trame}    ", end="", flush=True)

        except pygame.error:
            # Sécurité supplémentaire si la manette coupe pile pendant la lecture
            print("\n\n🚨 [ALERTE] Perte de communication avec la manette !")
            manette = None

        time.sleep(INTERVALLE_ENVOI)

except KeyboardInterrupt:
    print("\n\nArrêt du programme.")
finally:
    sock.close()
    pygame.quit()
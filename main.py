import pygame
import socket
import os

# ==========================================
# 1. CONFIGURATION RÉSEAU & FICHIER IMAGE
# ==========================================
ESP_IP = "10.13.219.10"      # IP du Point d'Accès de l'ESP32
ESP_PORT = 4210
FPS = 30

DOSSIER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
CHEMIN_IMAGE_MANETTE = os.path.join(DOSSIER_SCRIPT, "assets", "manette_xbox.png")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
TRAME_NEUTRE = "JXG:0.0,JYG:0.0,JXD:0.0,JYD:0.0,LT:0,RT:0,A:0,B:0,X:0,Y:0,LB:0,RB:0,HX:0,HY:0"

# ==========================================
# 2. INITIALISATION PYGAME & PLEIN ÉCRAN
# ==========================================
pygame.init()
pygame.joystick.init()

est_plein_ecran = True
ecran = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
LARGEUR, HAUTEUR = ecran.get_size()
pygame.display.set_caption("Projet RACE - Télémétrie Manette Xbox")
horloge = pygame.time.Clock()

police_btn = pygame.font.SysFont("Segoe UI", 16, bold=True)
police_lbl = pygame.font.SysFont("Segoe UI", 15, bold=True)
police_titre = pygame.font.SysFont("Segoe UI", 19, bold=True)
police_val = pygame.font.SysFont("Consolas", 16, bold=True)

# Palette FULL BLACK & Néon
NOIR_PUR = (0, 0, 0)
NOIR_BANDEAU = (5, 5, 7)
BORDURE_SOMBRE = (35, 35, 42)
GRIS_METAL = (110, 115, 128)
BLANC = (242, 244, 248)

VERT_XBOX = (16, 200, 75)
ROUGE_B = (235, 55, 55)
ROUGE_SURVOL = (255, 80, 80)
GRIS_BTN = (25, 25, 30)
GRIS_BTN_SURVOL = (48, 48, 58)
BLEU_X = (45, 145, 245)
JAUNE_Y = (245, 195, 30)
ORANGE_NEON = (255, 115, 0)

# Chargement de l'image source
image_source = None
if os.path.exists(CHEMIN_IMAGE_MANETTE):
    image_source = pygame.image.load(CHEMIN_IMAGE_MANETTE).convert()
    # Rend le noir pur transparent ; sur fond NOIR_PUR (0,0,0), la fusion est invisible
    image_source.set_colorkey((0, 0, 0))
    print(f"✅ Image chargée : {CHEMIN_IMAGE_MANETTE}")
else:
    print(f"⚠️ Image introuvable : {CHEMIN_IMAGE_MANETTE}")

manette = None
lt_activee = False
rt_activee = False

def basculer_plein_ecran():
    global ecran, LARGEUR, HAUTEUR, est_plein_ecran
    est_plein_ecran = not est_plein_ecran
    if est_plein_ecran:
        ecran = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        ecran = pygame.display.set_mode((1024, 650), pygame.RESIZABLE)
    LARGEUR, HAUTEUR = ecran.get_size()

def connecter_manette():
    global lt_activee, rt_activee
    if pygame.joystick.get_count() > 0:
        joy = pygame.joystick.Joystick(0)
        joy.init()
        lt_activee = False
        rt_activee = False
        print(f"\n✅ Manette connectée : {joy.get_name()}")
        return joy
    return None

def nettoyer(valeur, seuil=0.15):
    return 0.0 if abs(valeur) < seuil else round(valeur, 2)

# ==========================================
# 3. FONCTIONS D'AFFICHAGE SUPERPOSÉES (HUD)
# ==========================================
def dessiner_halo_actif(surface, cx, cy, rayon, couleur, lettre=""):
    """Dessine un voyant lumineux semi-transparent parfaitement centré sur la touche."""
    calque = pygame.Surface((rayon * 2 + 12, rayon * 2 + 12), pygame.SRCALPHA)
    centre = (rayon + 6, rayon + 6)
    pygame.draw.circle(calque, (*couleur, 95), centre, rayon + 5)
    pygame.draw.circle(calque, (*couleur, 200), centre, rayon)
    pygame.draw.circle(calque, (255, 255, 255, 240), centre, rayon, 2)
    surface.blit(calque, (cx - rayon - 6, cy - rayon - 6))

    if lettre:
        txt = police_btn.render(lettre, True, (10, 10, 12))
        surface.blit(txt, txt.get_rect(center=(cx, cy)))

def dessiner_stick_hud(surface, cx, cy, rayon_max, jx, jy, clic):
    """Affiche un réticule et un pointeur dynamique sur les joysticks."""
    sx = int(cx + jx * rayon_max)
    sy = int(cy + jy * rayon_max)
    actif = (abs(jx) > 0 or abs(jy) > 0 or clic)

    if actif:
        calque = pygame.Surface((rayon_max * 3, rayon_max * 3), pygame.SRCALPHA)
        c = (rayon_max * 3 // 2, rayon_max * 3 // 2)
        pygame.draw.circle(calque, (*BLANC, 60), c, rayon_max + 8, 2)
        surface.blit(calque, (cx - c[0], cy - c[1]))

        pygame.draw.line(surface, BLANC, (cx, cy), (sx, sy), 3)
        col = ORANGE_NEON if clic else BLANC
        pygame.draw.circle(surface, col, (sx, sy), 12)
        pygame.draw.circle(surface, BLANC, (sx, sy), 12, 2)

def dessiner_gachette_analogique(surface, x, y, largeur, hauteur, titre, pct, couleur_jauge):
    # Fond noir profond pour s'intégrer au thème Full Black
    pygame.draw.rect(surface, (10, 10, 14), (x, y, largeur, hauteur), border_radius=12)
    h_val = int((pct / 100.0) * (hauteur - 6))
    if h_val > 0:
        pygame.draw.rect(
            surface,
            couleur_jauge,
            (x + 3, y + hauteur - 3 - h_val, largeur - 6, h_val),
            border_radius=9
        )
    for frac in (0.25, 0.5, 0.75):
        gy = int(y + hauteur * frac)
        pygame.draw.line(surface, (45, 45, 55), (x + 5, gy), (x + largeur - 5, gy), 1)

    pygame.draw.rect(surface, BORDURE_SOMBRE, (x, y, largeur, hauteur), 2, border_radius=12)

    lbl_top = police_lbl.render(titre, True, BLANC)
    surface.blit(lbl_top, (x + largeur // 2 - lbl_top.get_width() // 2, y - 28))

    lbl_pct = police_val.render(f"{pct:3d}%", True, couleur_jauge if pct > 0 else GRIS_METAL)
    surface.blit(lbl_pct, (x + largeur // 2 - lbl_pct.get_width() // 2, y + hauteur + 10))

def dessiner_bouton_barre(surface, rect, texte, pos_souris, col_base, col_survol, bordure_claire):
    survol = rect.collidepoint(pos_souris)
    couleur = col_survol if survol else col_base
    pygame.draw.rect(surface, couleur, rect, border_radius=6)
    pygame.draw.rect(surface, BLANC if survol else bordure_claire, rect, 2, border_radius=6)
    txt = police_lbl.render(texte, True, BLANC)
    surface.blit(txt, txt.get_rect(center=rect.center))

# ==========================================
# 4. BOUCLE PRINCIPALE
# ==========================================
manette = connecter_manette()
programme_actif = True

try:
    while programme_actif:
        pos_souris = pygame.mouse.get_pos()

        rect_quitter = pygame.Rect(LARGEUR - 135, 10, 115, 32)
        rect_plein_ecran = pygame.Rect(LARGEUR - 295, 10, 148, 32)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                programme_actif = False
            elif event.type == pygame.VIDEORESIZE and not est_plein_ecran:
                LARGEUR, HAUTEUR = event.w, event.h
                ecran = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if rect_quitter.collidepoint(event.pos):
                    programme_actif = False
                elif rect_plein_ecran.collidepoint(event.pos):
                    basculer_plein_ecran()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    programme_actif = False
                elif event.key == pygame.K_F11:
                    basculer_plein_ecran()

        # Valeurs par défaut
        jx_g = jy_g = jx_d = jy_d = 0.0
        lt = rt = 0
        btn_a = btn_b = btn_x = btn_y = btn_lb = btn_rb = 0
        btn_view = btn_menu = btn_l3 = btn_r3 = 0
        hat_x = hat_y = 0

        # Lecture manette & envoi UDP
        if pygame.joystick.get_count() == 0:
            if manette is not None:
                sock.sendto(TRAME_NEUTRE.encode('utf-8'), (ESP_IP, ESP_PORT))
                manette = None
        else:
            if manette is None:
                manette = connecter_manette()

            if manette is not None:
                try:
                    jx_g = nettoyer(manette.get_axis(0))
                    jy_g = nettoyer(manette.get_axis(1))
                    jx_d = nettoyer(manette.get_axis(2))
                    jy_d = nettoyer(manette.get_axis(3))

                    raw_lt = manette.get_axis(4)
                    raw_rt = manette.get_axis(5)
                    if raw_lt != 0.0: lt_activee = True
                    if raw_rt != 0.0: rt_activee = True

                    lt = min(100, round((raw_lt + 1) / 2 * 100)) if lt_activee else 0
                    rt = min(100, round((raw_rt + 1) / 2 * 100)) if rt_activee else 0
                    if lt <= 5: lt = 0
                    if rt <= 5: rt = 0

                    btn_a = manette.get_button(0)
                    btn_b = manette.get_button(1)
                    btn_x = manette.get_button(2)
                    btn_y = manette.get_button(3)
                    btn_lb = manette.get_button(4)
                    btn_rb = manette.get_button(5)
                    if manette.get_numbuttons() > 9:
                        btn_view = manette.get_button(6)
                        btn_menu = manette.get_button(7)
                        btn_l3 = manette.get_button(8)
                        btn_r3 = manette.get_button(9)

                    if manette.get_numhats() > 0:
                        hat_x, hat_y = manette.get_hat(0)

                    trame = (
                        f"JXG:{jx_g},JYG:{jy_g},JXD:{jx_d},JYD:{jy_d},"
                        f"LT:{lt},RT:{rt},"
                        f"A:{btn_a},B:{btn_b},X:{btn_x},Y:{btn_y},LB:{btn_lb},RB:{btn_rb},"
                        f"HX:{hat_x},HY:{hat_y}"
                    )
                    sock.sendto(trame.encode('utf-8'), (ESP_IP, ESP_PORT))

                except pygame.error:
                    sock.sendto(TRAME_NEUTRE.encode('utf-8'), (ESP_IP, ESP_PORT))
                    manette = None

        # ==========================================
        # 5. RENDU GRAPHIQUE FULL BLACK
        # ==========================================
        ecran.fill(NOIR_PUR)
        echelle = min(LARGEUR / 960.0, HAUTEUR / 620.0)
        CX, CY = LARGEUR // 2, HAUTEUR // 2

        # Barre supérieure noire avec filet discret
        pygame.draw.rect(ecran, NOIR_BANDEAU, (0, 0, LARGEUR, 52))
        pygame.draw.line(ecran, BORDURE_SOMBRE, (0, 52), (LARGEUR, 52), 1)
        if manette is not None:
            statut_txt = f"MANETTE : {manette.get_name()}  |  ESP32 : {ESP_IP}:{ESP_PORT}"
            statut_col = ORANGE_NEON
        else:
            statut_txt = "EN ATTENTE D'UNE MANETTE XBOX (USB / BLUETOOTH)..."
            statut_col = ROUGE_B
        ecran.blit(police_titre.render(statut_txt, True, statut_col), (20, 14))

        label_pe = "FENÊTRÉ" if est_plein_ecran else "PLEIN ÉCRAN"
        dessiner_bouton_barre(ecran, rect_plein_ecran, label_pe, pos_souris, GRIS_BTN, GRIS_BTN_SURVOL, BORDURE_SOMBRE)
        dessiner_bouton_barre(ecran, rect_quitter, "QUITTER", pos_souris, ROUGE_B, ROUGE_SURVOL, (255, 160, 160))

        # Affichage de la manette néon centrée
        img_w = int(680 * echelle)
        img_h = int(382 * echelle)
        img_rect = pygame.Rect(0, 0, img_w, img_h)
        img_rect.center = (CX, CY)

        if image_source is not None:
            img_redim = pygame.transform.smoothscale(image_source, (img_w, img_h))
            ecran.blit(img_redim, img_rect)
        else:
            pygame.draw.rect(ecran, (15, 15, 18), img_rect, border_radius=30)
            pygame.draw.rect(ecran, ORANGE_NEON, img_rect, 2, border_radius=30)
            msg1 = police_titre.render("Image 'assets/manette_xbox.png' introuvable", True, BLANC)
            ecran.blit(msg1, msg1.get_rect(center=(CX, CY)))

        # ==========================================
        # 6. EMPLACEMENTS DES TOUCHES SUR L'IMAGE
        # ==========================================
        def pos_sur_image(px, py):
            return (int(img_rect.left + px * img_w), int(img_rect.top + py * img_h))

        # Bumpers LB / RB (alignés sur les épaules de la manette)
        if btn_lb:
            dessiner_halo_actif(ecran, *pos_sur_image(0.321, 0.122), int(20 * echelle), BLANC, "LB")
        if btn_rb:
            dessiner_halo_actif(ecran, *pos_sur_image(0.677, 0.122), int(20 * echelle), BLANC, "RB")

        # Boutons A, B, X, Y (alignés exactement sur les cercles néon Y, X, B, A)
        r_abxy = int(15 * echelle)
        if btn_y: dessiner_halo_actif(ecran, *pos_sur_image(0.679, 0.243), r_abxy, JAUNE_Y, "Y")
        if btn_x: dessiner_halo_actif(ecran, *pos_sur_image(0.631, 0.329), r_abxy, BLEU_X, "X")
        if btn_b: dessiner_halo_actif(ecran, *pos_sur_image(0.725, 0.329), r_abxy, ROUGE_B, "B")
        if btn_a: dessiner_halo_actif(ecran, *pos_sur_image(0.679, 0.413), r_abxy, VERT_XBOX, "A")

        # Boutons centraux View / Menu
        r_petit = int(10 * echelle)
        if btn_view: dessiner_halo_actif(ecran, *pos_sur_image(0.452, 0.329), r_petit, BLANC)
        if btn_menu: dessiner_halo_actif(ecran, *pos_sur_image(0.550, 0.329), r_petit, BLANC)

        # Croix directionnelle (D-Pad)
        r_dpad = int(12 * echelle)
        if hat_y == 1:  dessiner_halo_actif(ecran, *pos_sur_image(0.405, 0.465), r_dpad, BLANC)
        if hat_y == -1: dessiner_halo_actif(ecran, *pos_sur_image(0.405, 0.575), r_dpad, BLANC)
        if hat_x == -1: dessiner_halo_actif(ecran, *pos_sur_image(0.375, 0.520), r_dpad, BLANC)
        if hat_x == 1:  dessiner_halo_actif(ecran, *pos_sur_image(0.435, 0.520), r_dpad, BLANC)

        # Joysticks Gauche (L3) et Droit (R3)
        dessiner_stick_hud(ecran, *pos_sur_image(0.319, 0.320), int(25 * echelle), jx_g, jy_g, btn_l3)
        dessiner_stick_hud(ecran, *pos_sur_image(0.590, 0.500), int(25 * echelle), jx_d, jy_d, btn_r3)

        # Jauges analogiques LT et RT
        larg_jauge = int(68 * echelle)
        haut_jauge = int(280 * echelle)
        marge_jauge = int(345 * echelle)
        dessiner_gachette_analogique(
            ecran, CX - marge_jauge - larg_jauge, CY - haut_jauge // 2,
            larg_jauge, haut_jauge, "LT (FREIN)", lt, ROUGE_B
        )
        dessiner_gachette_analogique(
            ecran, CX + marge_jauge, CY - haut_jauge // 2,
            larg_jauge, haut_jauge, "RT (GAZ)", rt, VERT_XBOX
        )

        # Bandeau télémétrie noir en bas
        pygame.draw.rect(ecran, NOIR_BANDEAU, (0, HAUTEUR - 44, LARGEUR, 44))
        pygame.draw.line(ecran, BORDURE_SOMBRE, (0, HAUTEUR - 44), (LARGEUR, HAUTEUR - 44), 1)
        telemetrie = (
            f"DIR (JXG): {jx_g:+.2f}  |  JYG: {jy_g:+.2f}  |  "
            f"JXD: {jx_d:+.2f}  |  JYD: {jy_d:+.2f}  |  "
            f"GAZ (RT): {rt:3d}%  |  FREIN (LT): {lt:3d}%"
        )
        txt_tel = police_val.render(telemetrie, True, BLANC)
        ecran.blit(txt_tel, (LARGEUR // 2 - txt_tel.get_width() // 2, HAUTEUR - 30))

        pygame.display.flip()
        horloge.tick(FPS)

except KeyboardInterrupt:
    print("\n\nArrêt du programme.")
finally:
    sock.sendto(TRAME_NEUTRE.encode('utf-8'), (ESP_IP, ESP_PORT))
    sock.close()
    pygame.quit()

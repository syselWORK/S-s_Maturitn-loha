from settings import *
import math
import os
import random
import pygame
import databaze 

JMENO_HRACE = input("Zadej jméno hráče: ").strip() or "hrac"

pygame.init()
okno = pygame.display.set_mode((SIRKA, VYSKA))
pygame.display.set_caption("Cesta k milionu")
hodiny = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
font_velky = pygame.font.SysFont(None, 56)


slozka = os.path.dirname(os.path.abspath(__file__))
car = os.path.join(slozka, OBRAZEK_AUTA)
if os.path.exists(car):
    obrazek_auta = pygame.image.load(car).convert_alpha()
    obrazek_auta = pygame.transform.smoothscale(obrazek_auta, VELIKOST_AUTA)
else:
    obrazek_auta = pygame.Surface(VELIKOST_AUTA, pygame.SRCALPHA)
    pygame.draw.rect(obrazek_auta, (255, 201, 40), (0, 0, *VELIKOST_AUTA), border_radius=8)
    pygame.draw.rect(obrazek_auta, (30, 40, 60), (38, 4, 12, 22), border_radius=3)  # předek 
    pygame.draw.rect(obrazek_auta, (30, 40, 60), (8, 4, 8, 22), border_radius=3)    

# data base prefire
hra = {"penize": 0, "motor": 0, "tarif": 0, "magnet": 0, "nitro": 0, "jizdy": 0, "vyhral": False}
databaze_funguje = True
try:
    databaze.vytvor_tabulku()
    ulozena = databaze.nacti(JMENO_HRACE)
    if ulozena:
        hra.update(ulozena)
        print(f"Vítej zpět, {JMENO_HRACE}! Máš {hra['penize']} Kč.")
    else:
        print(f"Nový hráč {JMENO_HRACE}, začínáš od nuly.")
except Exception as chyba:
    databaze_funguje = False
    print("Nepodařilo se připojit k databázi, hra se nebude ukládat:", chyba)


def uloz():
    if not databaze_funguje:
        return
    try:
        databaze.uloz(JMENO_HRACE, hra)
    except Exception as chyba:
        print("Chyba při ukládání:", chyba)


def nasobic():
    return 1.7 ** hra["tarif"]


def max_rychlost():
    return 420 * (1 + 0.16 * hra["motor"])


def penize_text(n):
    return f"{int(n):,} Kč".replace(",", " ")


def nahodne_misto():
    return [random.randint(100, SVET - 100), random.randint(100, SVET - 100)]


# ---------------- garaz (vylepseni) ----------------
VYLEPSENI = [
    # klavesa, nazev, klic, max uroven, funkce na cenu
    ("1", "Lepší tarif (zákazníci platí ×1,7)", "tarif", 8, lambda l: int(1200 * 2.2 ** l)),
    ("2", "Silnější motor (+16 % rychlost)", "motor", 5, lambda l: int(1000 * 2.4 ** l)),
    ("3", "Magnet na peníze", "magnet", 3, lambda l: int(800 * 2.5 ** l)),
    ("4", "Nitro (Shift = turbo)", "nitro", 1, lambda l: 5000),
]


def kup(index):
    _, _, klic, mx, cena = VYLEPSENI[index]
    c = cena(hra[klic])
    if hra[klic] < mx and hra["penize"] >= c:
        hra["penize"] -= c
        hra[klic] += 1
        uloz()



auto = {"x": SVET / 2, "y": SVET / 2, "uhel": 0.0, "v": 0.0, "nitro": 1.0}
penize_na_zemi = [{"x": p[0], "y": p[1]} for p in (nahodne_misto() for _ in range(50))]
JMENA = ["Pan Novák", "Paní Dvořáková", "Turistka", "Student", "Babička s dortem",
         "Podnikatel", "Fotbalista", "Zpěvačka", "Pan doktor", "Kuchař", "Pilot"]
texty = []  # letajici napisy: [x, y, text, barva, zivot]


def nova_zakazka():
    while True:
        p = nahodne_misto()
        if math.dist(p, (auto["x"], auto["y"])) > 500:
            return {"stav": "vyzvednout", "x": p[0], "y": p[1], "jmeno": random.choice(JMENA)}


zakazka = nova_zakazka()


random.seed(7)
stromy = [nahodne_misto() for _ in range(120)]
rybniky = [(*nahodne_misto(), random.randint(60, 130), random.randint(40, 80)) for _ in range(12)]


DLAZDICE = 256
trava = pygame.Surface((DLAZDICE, DLAZDICE))
trava.fill((92, 158, 78))
for _ in range(60):
    odstin = random.choice([(84, 148, 70), (100, 168, 84), (78, 138, 66)])
    pygame.draw.circle(trava, odstin, (random.randint(0, DLAZDICE), random.randint(0, DLAZDICE)), random.randint(6, 22))
for _ in range(14):
    kx, ky = random.randint(4, DLAZDICE - 4), random.randint(4, DLAZDICE - 4)
    pygame.draw.circle(trava, random.choice([(255, 240, 120), (255, 255, 255), (240, 130, 170)]), (kx, ky), 3)
random.seed()


def kresli_svet(kam_x, kam_y):
    okno.fill((20, 60, 30))  
    
    zx = -int(kam_x) % DLAZDICE - DLAZDICE
    zy = -int(kam_y) % DLAZDICE - DLAZDICE
    for x in range(zx, SIRKA, DLAZDICE):
        for y in range(zy, VYSKA, DLAZDICE):
            okno.blit(trava, (x, y))
    
    for rx, ry, sx, sy in rybniky:
        pygame.draw.ellipse(okno, (194, 178, 128), (rx - kam_x - sx - 8, ry - kam_y - sy - 8, 2 * sx + 16, 2 * sy + 16))
        pygame.draw.ellipse(okno, (70, 140, 200), (rx - kam_x - sx, ry - kam_y - sy, 2 * sx, 2 * sy))
        pygame.draw.ellipse(okno, (120, 180, 230), (rx - kam_x - sx / 2, ry - kam_y - sy / 2, sx / 2, sy / 3))
   
    for i in range(0, SVET + 1, 400):
        x = i - kam_x
        y = i - kam_y
        pygame.draw.rect(okno, (70, 74, 82), (x - 40, -kam_y, 80, SVET))
        pygame.draw.rect(okno, (70, 74, 82), (-kam_x, y - 40, SVET, 80))
    for i in range(0, SVET + 1, 400):
        for j in range(0, SVET, 60):
            pygame.draw.rect(okno, (220, 220, 220), (i - kam_x - 2, j - kam_y, 4, 30))
            pygame.draw.rect(okno, (220, 220, 220), (j - kam_x, i - kam_y - 2, 30, 4))
    for sx, sy in stromy:
        pygame.draw.circle(okno, (40, 95, 40), (sx - kam_x, sy - kam_y), 18)
        pygame.draw.circle(okno, (60, 125, 55), (sx - kam_x - 5, sy - kam_y - 5), 9)
    # okraj
    pygame.draw.rect(okno, (20, 20, 20), (-kam_x, -kam_y, SVET, SVET), 6)


def kresli_minimapu():
    m = 150
    k = m / SVET
    x0, y0 = SIRKA - m - 10, 10
    pygame.draw.rect(okno, (30, 33, 40), (x0, y0, m, m), border_radius=8)
    barva = (61, 220, 132) if zakazka["stav"] == "vyzvednout" else (255, 201, 40)
    pygame.draw.circle(okno, barva, (x0 + zakazka["x"] * k, y0 + zakazka["y"] * k), 6)
    pygame.draw.circle(okno, (255, 255, 255), (x0 + auto["x"] * k, y0 + auto["y"] * k), 4)


def kresli_garaz():
    s = pygame.Surface((SIRKA, VYSKA), pygame.SRCALPHA)
    s.fill((0, 0, 0, 200))
    okno.blit(s, (0, 0))
    okno.blit(font_velky.render("GARÁŽ", True, (255, 201, 40)), (100, 80))
    okno.blit(font.render("Peníze: " + penize_text(hra["penize"]), True, (255, 255, 255)), (100, 140))
    for i, (kl, nazev, klic, mx, cena) in enumerate(VYLEPSENI):
        lv = hra[klic]
        konec = "MAX" if lv >= mx else penize_text(cena(lv))
        barva = (61, 220, 132) if lv < mx and hra["penize"] >= cena(lv) else (150, 150, 150)
        radek = f"[{kl}]  {nazev}   úroveň {lv}/{mx}   cena: {konec}"
        okno.blit(font.render(radek, True, barva), (100, 200 + i * 50))
    okno.blit(font.render("Stiskni číslo pro nákup, G pro návrat", True, (200, 200, 200)), (100, 450))



garaz = False
vzdalenost = 0
bezi = True
while bezi:
    dt = min(hodiny.tick(60) / 1000, 0.05)

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            bezi = False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_g:
                garaz = not garaz
            if garaz and e.unicode in "1234" and e.unicode:
                kup(int(e.unicode) - 1)
            if e.key == pygame.K_ESCAPE:
                bezi = False

    if not garaz:
        k = pygame.key.get_pressed()
        plyn = k[pygame.K_UP] or k[pygame.K_w]
        brzda = k[pygame.K_DOWN] or k[pygame.K_s]
        doleva = k[pygame.K_LEFT] or k[pygame.K_a]
        doprava = k[pygame.K_RIGHT] or k[pygame.K_d]
        turbo = hra["nitro"] and (k[pygame.K_LSHIFT] or k[pygame.K_RSHIFT]) and plyn and auto["nitro"] > 0.02

        
        if turbo:
            auto["nitro"] = max(0, auto["nitro"] - dt * 0.45)
        else:
            auto["nitro"] = min(1, auto["nitro"] + dt * 0.12)

        
        nejvic = max_rychlost() * (1.55 if turbo else 1)
        if plyn:
            auto["v"] += (900 if turbo else 520) * dt
        elif brzda:
            auto["v"] -= (1000 if auto["v"] > 0 else 380) * dt
        else:
            auto["v"] *= 0.4 ** dt
        auto["v"] = max(-max_rychlost() * 0.4, min(auto["v"], nejvic))

        zataceni = (1 if doprava else 0) - (1 if doleva else 0)
        smer = -1 if auto["v"] < 0 else 1
        auto["uhel"] += zataceni * 3.1 * dt * min(1, abs(auto["v"]) / 150) * smer

        auto["x"] += math.cos(auto["uhel"]) * auto["v"] * dt
        auto["y"] += math.sin(auto["uhel"]) * auto["v"] * dt
       
        if not 20 < auto["x"] < SVET - 20 or not 20 < auto["y"] < SVET - 20:
            auto["x"] = max(20, min(SVET - 20, auto["x"]))
            auto["y"] = max(20, min(SVET - 20, auto["y"]))
            auto["v"] *= -0.3

        
        dosah_magnetu = 30 + hra["magnet"] * 55
        for p in penize_na_zemi:
            d = math.dist((p["x"], p["y"]), (auto["x"], auto["y"]))
            if hra["magnet"] and 20 < d < dosah_magnetu:
                p["x"] += (auto["x"] - p["x"]) / d * 420 * dt
                p["y"] += (auto["y"] - p["y"]) / d * 420 * dt
            if d < 28:
                hodnota = int(25 * nasobic())
                hra["penize"] += hodnota
                texty.append([p["x"], p["y"], "+" + penize_text(hodnota), (61, 220, 132), 1.5])
                p["x"], p["y"] = nahodne_misto()

        # quests 
        vzdalenost = math.dist((zakazka["x"], zakazka["y"]), (auto["x"], auto["y"]))
        if zakazka["stav"] == "vezu":
            zakazka["cas"] += dt
        if vzdalenost < 45:
            if zakazka["stav"] == "vyzvednout":
                while True:
                    cil = nahodne_misto()
                    delka = math.dist(cil, (zakazka["x"], zakazka["y"]))
                    if delka > 900:
                        break
                texty.append([auto["x"], auto["y"] - 30, "Nastoupil: " + zakazka["jmeno"], (61, 220, 132), 1.5])
                zakazka = {"stav": "vezu", "x": cil[0], "y": cil[1], "jmeno": zakazka["jmeno"],
                           "jizdne": int(delka * 0.6 * nasobic()),
                           "limit": delka / (max_rychlost() * 0.5) + 8, "cas": 0}
            else:
                vcas = zakazka["cas"] <= zakazka["limit"]
                vyplata = zakazka["jizdne"] + (zakazka["jizdne"] // 2 if vcas else 0)
                hra["penize"] += vyplata
                hra["jizdy"] += 1
                napis = "+" + penize_text(vyplata) + (" (spropitné!)" if vcas else "")
                texty.append([auto["x"], auto["y"] - 30, napis, (255, 201, 40), 1.8])
                zakazka = nova_zakazka()
                uloz()

        for t in texty:
            t[1] -= 30 * dt
            t[4] -= dt
        texty = [t for t in texty if t[4] > 0]

    
    kam_x = auto["x"] - SIRKA / 2
    kam_y = auto["y"] - VYSKA / 2
    kresli_svet(kam_x, kam_y)

    for p in penize_na_zemi:
        pygame.draw.rect(okno, (47, 174, 98), (p["x"] - kam_x - 10, p["y"] - kam_y - 7, 20, 14), border_radius=3)

    barva = (61, 220, 132) if zakazka["stav"] == "vyzvednout" else (255, 201, 40)
    pulz = 45 + math.sin(pygame.time.get_ticks() / 200) * 5
    pygame.draw.circle(okno, barva, (zakazka["x"] - kam_x, zakazka["y"] - kam_y), pulz, 4)

    otocene = pygame.transform.rotate(obrazek_auta, -math.degrees(auto["uhel"]))
    okno.blit(otocene, otocene.get_rect(center=(SIRKA / 2, VYSKA / 2)))

    
    if vzdalenost > 160:
        u = math.atan2(zakazka["y"] - auto["y"], zakazka["x"] - auto["x"])
        sx, sy = SIRKA / 2 + math.cos(u) * 70, VYSKA / 2 + math.sin(u) * 70
        body = [(sx + math.cos(u) * 16, sy + math.sin(u) * 16),
                (sx + math.cos(u + 2.5) * 12, sy + math.sin(u + 2.5) * 12),
                (sx + math.cos(u - 2.5) * 12, sy + math.sin(u - 2.5) * 12)]
        pygame.draw.polygon(okno, barva, body)

    for x, y, txt, b, _ in texty:
        okno.blit(font.render(txt, True, b), (x - kam_x - 40, y - kam_y))


    okno.blit(font_velky.render(penize_text(hra["penize"]), True, (255, 201, 40)), (15, 12))
    pygame.draw.rect(okno, (60, 60, 60), (15, 60, 300, 10), border_radius=5)
    pygame.draw.rect(okno, (61, 220, 132), (15, 60, 300 * min(1, hra["penize"] / CIL), 10), border_radius=5)
    if zakazka["stav"] == "vyzvednout":
        info = f"Vyzvedni: {zakazka['jmeno']}  ({int(vzdalenost / 10)} m)"
    else:
        zbyva = max(0, int(zakazka["limit"] - zakazka["cas"]))
        info = f"Vezeš: {zakazka['jmeno']}  ({int(vzdalenost / 10)} m)  spropitné: {zbyva} s"
    okno.blit(font.render(info, True, (255, 255, 255)), (15, 80))
    okno.blit(font.render("Šipky/WASD jízda, Shift nitro, G garáž", True, (220, 220, 220)), (15, VYSKA - 30))
    if hra["nitro"]:
        pygame.draw.rect(okno, (60, 60, 60), (SIRKA - 160, 170, 150, 8))
        pygame.draw.rect(okno, (79, 195, 255), (SIRKA - 160, 170, 150 * auto["nitro"], 8))
    kresli_minimapu()

    if garaz:
        kresli_garaz()

    if hra["penize"] >= CIL and not hra["vyhral"]:
        hra["vyhral"] = True
        uloz()
        texty.append([auto["x"] - 100, auto["y"] - 80, "JSI MILIONÁŘ!", (255, 201, 40), 6])

    pygame.display.flip()

uloz()
pygame.quit()


import os
import subprocess
import sys
import pygame

pygame.init()
okno = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Menu")
font = pygame.font.SysFont(None, 40)

hrat = pygame.Rect(200, 150, 200, 50)
konec = pygame.Rect(200, 230, 200, 50)

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN:
            if hrat.collidepoint(e.pos):
                pygame.quit()
                hra = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cesta_k_milionu.py")
                subprocess.run([sys.executable, hra])
                sys.exit()
            if konec.collidepoint(e.pos):
                pygame.quit()
                sys.exit()

    okno.fill((40, 40, 40))
    for tlacitko, text in ((hrat, "Hrát"), (konec, "Konec")):
        pygame.draw.rect(okno, (200, 200, 200), tlacitko)
        popisek = font.render(text, True, (0, 0, 0))
        okno.blit(popisek, popisek.get_rect(center=tlacitko.center))

    pygame.display.flip()

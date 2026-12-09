"""Surcouche TERA 24 (modèle envoyé par JILANI MONEY le 04/12/2026), tous les textes remplaçables.
python3 surcouche.py config.json dossier_sortie
config : {"ville","date","etiquette","l1_noir","l1_rouge","l2_blanc","l2_rouge", "sources": ["BFMTV", ...] (facultatif)}
Sorties : haut.png (tag + logo, permanent), bas.png (bloc titre 0-5 s), surcouche_modifiee.png (taille d'origine),
          source_K.png (étiquette « SOURCE : … » pour chaque média de "sources")."""
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
import os
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = ICI + '/assets/overlay_src.png'
RC7 = ICI + '/assets/polices/RobotoCondensed-700.ttf'

a = np.array(Image.open(SRC).convert('RGBA'))
Hs, Ws = a.shape[:2]
yy = np.arange(Hs)[:, None]; xx = np.arange(Ws)[None, :]
LIM = 560
SX = 0.84   # le modèle utilise une police plus étroite

def canaux(): return [a[..., k].astype(int) for k in range(4)]
def effacer(img, m, r=4):
    m = cv2.dilate(m.astype(np.uint8) * 255, np.ones((3, 3), np.uint8), iterations=2)
    rgb = cv2.inpaint(np.ascontiguousarray(img[..., :3]), m, r, cv2.INPAINT_TELEA)
    out = img.copy(); out[..., :3] = rgb; return out
def taille_pour(chemin, cap):
    f = ImageFont.truetype(chemin, 200); l, t, r, b = f.getbbox('H'); return max(8, round(200 * cap / (b - t)))
def texte(txt, chemin, cap, coul, penche=0.0, ombre=None):
    f = ImageFont.truetype(chemin, taille_pour(chemin, cap))
    _, tH, _, _ = f.getbbox('H'); l, t, r, b = f.getbbox(txt)
    pad = 24; w, h = r - l + 2 * pad + int(abs(penche) * cap) + 4, b - tH + 2 * pad + 10
    im = Image.new('RGBA', (w, h))
    if ombre:
        s = Image.new('RGBA', (w, h)); ImageDraw.Draw(s).text((pad - l + 2, pad - tH + 2), txt, font=f, fill=ombre)
        im = Image.alpha_composite(im, s.filter(ImageFilter.GaussianBlur(1.5)))
    ImageDraw.Draw(im).text((pad - l, pad - tH), txt, font=f, fill=coul)
    if penche:
        base = pad + cap
        im = im.transform(im.size, Image.AFFINE, (1, penche, -penche * base, 0, 1, 0), Image.BICUBIC)
    return im, pad
def poser(dst, calq, x, ytop, pad):
    d = Image.fromarray(dst); d.alpha_composite(calq, (int(x - pad), int(ytop - pad))); return np.array(d)
def ligne_titre(txt, cap, coul, x0, xmax, ytop, penche, ombre=None):
    global a
    c, p = texte(txt, RC7, cap, coul, penche, ombre)
    c = c.resize((int(c.width * SX), c.height), Image.LANCZOS); p = int(p * SX)
    lim = xmax - x0
    if c.width - 2 * p > lim:
        k = lim / (c.width - 2 * p); c = c.resize((int(c.width * k), c.height), Image.LANCZOS); p = int(p * k)
    a = poser(a, c, x0, ytop, p)

# ---------------------------------------------------------------- tag ville / date (barres recalibrées)
R, G, B, A = canaux()
a = effacer(a, (yy > 116) & (yy < 151) & (xx > 50) & (xx < 470) & (G > 120) & (A > 200))
x0v, x1v = 61, 457
cv, padv = texte(CFG['ville'], RC7, 23, (255, 255, 255, 255), ombre=(60, 0, 0, 160)); wv = cv.width - 2 * padv
def recalibrer(y0, y1, x0, x1, nouv):
    bande = a[y0:y1].copy()
    mid = cv2.resize(bande[:, x0:x1], (nouv, bande.shape[0]), interpolation=cv2.INTER_LINEAR)
    l = np.concatenate([bande[:, :x0], mid, bande[:, x1:LIM]], 1)
    l = l[:, :LIM] if l.shape[1] >= LIM else np.concatenate([l, np.zeros((l.shape[0], LIM - l.shape[1], 4), np.uint8)], 1)
    a[y0:y1, :LIM] = l
recalibrer(95, 150, x0v, x1v, max(60, wv + 4))
a = poser(a, cv, x0v, 122, padv)
R, G, B, A = canaux()
a = effacer(a, (yy > 155) & (yy < 190) & (xx > 50) & (xx < 480) & (R > 100) & (G < 150) & (R - G > 60) & (A > 200))
x0d, x1d = 90, 362
cd, padd = texte(CFG['date'], RC7, 23, (164, 8, 9, 255)); wd = cd.width - 2 * padd
recalibrer(150, 205, x0d, x1d, max(60, wd))
a = poser(a, cd, x0d, 158, padd)
fin_r = np.where(a[130, :LIM, 3] > 200)[0].max(); fin_b = np.where(a[175, :LIM, 3] > 200)[0].max()
a[140:160, max(fin_r, fin_b) + 6:LIM] = 0
if fin_b > fin_r:
    for y in range(146, 156):
        if int(a[y, fin_r + 8, 0]) - int(a[y, fin_r + 8, 1]) > 60: a[y, fin_r + 4:fin_b + 1] = a[157, fin_r + 4:fin_b + 1]

# ---------------------------------------------------------------- bloc titre du bas
R, G, B, A = canaux()
m_et = (yy >= 1320) & (yy <= 1360) & (xx > 55) & (xx < 415) & (R > 200) & (G > 150) & (B > 150) & (A > 200)
m_n1 = (yy >= 1378) & (yy <= 1425) & (xx > 70) & (xx < 818) & (R < 110) & (G < 110) & (B < 110) & (A > 200)
m_r1 = (yy >= 1424) & (yy <= 1475) & (xx > 60) & (xx < 793) & (R > 90) & (R - G > 50) & (A > 200)
m_b2 = (yy >= 1514) & (yy <= 1545) & (xx > 60) & (xx < 810) & (R > 150) & (G > 150) & (B > 150) & (A > 200)
m_r2 = (yy >= 1553) & (yy <= 1586) & (xx > 60) & (xx < 800) & (R > 70) & (R - G > 50) & (A > 200)
for m in (m_et, m_n1, m_r1, m_b2, m_r2): a = effacer(a, m, 5)
vide = a.copy()      # bloc titre sans texte (pour l'étiquette « SOURCE : … »)
ligne_titre(CFG['etiquette'], 30, (255, 255, 255, 255), 68, 405, 1325, 0.2, ombre=(70, 0, 0, 170))
ligne_titre(CFG['l1_noir'], 31, (14, 14, 16, 255), 78, 812, 1390, 0.0)
ligne_titre(CFG['l1_rouge'], 34, (193, 4, 8, 255), 68, 789, 1437, 0.2)
ligne_titre(CFG['l2_blanc'], 24, (255, 255, 255, 255), 70, 802, 1518, 0.0)
ligne_titre(CFG['l2_rouge'], 27, (193, 0, 0, 255), 79, 790, 1556, 0.2)

img = Image.fromarray(a).resize((1080, round(Hs * 1080 / Ws)), Image.LANCZOS)
plein = Image.new('RGBA', (1080, 1920)); plein.alpha_composite(img, (0, (1920 - img.height) // 2))
p = np.array(plein); haut = p.copy(); haut[900:] = 0; bas = p.copy(); bas[:900] = 0
Image.fromarray(haut).save(OUT + '/haut.png'); Image.fromarray(bas).save(OUT + '/bas.png')
Image.fromarray(a).save(OUT + '/surcouche_modifiee.png')

# ---------------------------------------------------------------- étiquette « SOURCE : MÉDIA » (à la place du titre, après 5 s)
for k, src in enumerate(CFG.get('sources', [])):
    a = np.zeros_like(vide); a[1308:1369, :470] = vide[1308:1369, :470]
    ligne_titre('SOURCE : ' + src.upper(), 30, (255, 255, 255, 255), 68, 420, 1325, 0.2, ombre=(70, 0, 0, 170))
    img = Image.fromarray(a).resize((1080, round(Hs * 1080 / Ws)), Image.LANCZOS)
    plein = Image.new('RGBA', (1080, 1920)); plein.alpha_composite(img, (0, (1920 - img.height) // 2))
    plein.save(OUT + f'/source_{k}.png')
print('ok')

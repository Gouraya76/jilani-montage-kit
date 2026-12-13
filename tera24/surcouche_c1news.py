"""Surcouche C1 NEWS (modèle envoyé par Jilani le 13/12/2026 : assets/c1news_overlay_src.png), textes remplaçables.
python3 surcouche_c1news.py config.json dossier_sortie
config : {"ville": "MARSEILLE, FRANCE", "date": "13 DÉCEMBRE 2026",
          "titre": "TITRE SUR UNE OU DEUX LIGNES" (retour à la ligne auto, ou « | » pour couper soi-même),
          "etiquette": "ACTUALITÉ" (facultatif, défaut ACTUALITÉ), "sources": ["BFMTV", ...] (facultatif)}
Sorties (mêmes noms que surcouche.py) : haut.png (lieu + date + logo, permanent), bas.png (étiquette + titre, 0-5 s),
          surcouche_modifiee.png, source_K.png (« SOURCE : … » dans l'étiquette rouge, après 5 s)."""
import sys, json, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = ICI + '/assets/c1news_overlay_src.png'
POL = ICI + '/assets/polices/'
M8, M9 = POL + 'Montserrat-800.ttf', POL + 'Montserrat-900.ttf'
W, H = 1080, 1920
BLANC, NAVY = (255, 255, 255, 255), (13, 19, 40, 255)
PENCHE = 0.2      # italique (les textes du modèle sont penchés)
DESCENTE_HAUT = int(CFG.get('descente_haut', 110))   # logo + lieu + date descendus d'~1 cm (demande de Jilani du 13/12/2026)

src = np.array(Image.open(SRC).convert('RGB'))
Hs, Ws = src.shape[:2]
yy = np.arange(Hs)[:, None]; xx = np.arange(Ws)[None, :]


# ------------------------------------------------ formes pleines redessinées (bords nets) : étiquette rouge et pavé blanc
def polygone(pts, k=4):
    im = Image.new('L', (Ws * k, Hs * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255)
    return np.asarray(im.resize((Ws, Hs), Image.BOX)).astype(np.float32) / 255
A_TAG = polygone([(69, 1165), (364, 1165), (347, 1221), (41.5, 1221)])
A_PAVE = polygone([(75.5, 1213.5), (933, 1213.5), (870.5, 1346.5), (10, 1346.5)]) * (1 - A_TAG)

def lisser(img, valide, sigma):
    """Remplit une forme avec ses propres couleurs très adoucies (efface les textes sans laisser de traces)."""
    v = valide.astype(np.float32)
    num = cv2.GaussianBlur(img.astype(np.float32) * v[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(v, (0, 0), sigma)[..., None]
    return num / np.maximum(den, 1e-4)

interieur_tag = cv2.erode((A_TAG > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
interieur_pave = cv2.erode((A_PAVE > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
coul_tag = lisser(src, interieur_tag & (src.min(2) < 110), 7)            # rouge sans les lettres blanches
coul_pave = lisser(src, interieur_pave & (src.max(2) > 175), 14)          # blanc sans les lettres foncées
# bord du pavé (ombre du haut, reflets) gardé tel quel, intérieur lissé
garde = cv2.GaussianBlur(cv2.erode((A_PAVE > 0.99).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 2)[..., None]
coul_pave = coul_pave * garde + src.astype(np.float32) * (1 - garde)

# effacer « LIEU, PAYS » et la date (fond noir)
img = src.copy()
for x0, y0, x1, y1 in [(70, 37, 330, 61), (70, 69, 330, 93)]:
    img[y0:y1, x0:x1] = 0
img[A_TAG > 0] = 0; img[A_PAVE > 0] = 0
img[1150:1214, 600:] = 0          # reflet blanc au-dessus du bandeau retiré (Jilani, 13/12/2026 : « petit truc blanc moche »)

# fond noir -> transparent (les lueurs gardent leur douceur), formes posées par-dessus
al = img.max(2).astype(np.float32) / 255.0
rgb = np.clip(img.astype(np.float32) / np.maximum(al, 1e-3)[..., None], 0, 255)
def poser_forme(rgb, al, coul, a):
    a3 = a[..., None]; out = rgb * al[..., None] * (1 - a3) + coul * a3
    al2 = al * (1 - a) + a; return out / np.maximum(al2, 1e-3)[..., None], al2
rgb, al = poser_forme(rgb, al, coul_pave, A_PAVE)
rgb, al = poser_forme(rgb, al, coul_tag, A_TAG)
calque = np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)
calque_tag = np.dstack([np.clip(coul_tag, 0, 255), A_TAG * 255]).astype(np.uint8)
m_tag_d = A_TAG > 0

S = W / Ws
def a_1080(c):
    im = Image.fromarray(c).resize((W, round(Hs * S)), Image.LANCZOS)
    p = Image.new('RGBA', (W, H)); p.alpha_composite(im, (0, (H - im.height) // 2)); return p
base = a_1080(calque)
tag_seul = a_1080(calque_tag)

# ------------------------------------------------ texte
def taille_pour(chemin, cap):
    f = ImageFont.truetype(chemin, 200); l, t, r, b = f.getbbox('H'); return max(8, round(200 * cap / (b - t)))
def texte(txt, chemin, cap, coul, penche=PENCHE, larg_max=None):
    """Calque RGBA serré sur le texte ; renvoie (calque, décalage du haut des majuscules)."""
    f = ImageFont.truetype(chemin, taille_pour(chemin, cap))
    _, tH, _, _ = f.getbbox('H'); l, t, r, b = f.getbbox(txt)
    pad = 12 + int(abs(penche) * cap); w, h = r - l + 2 * pad, b - min(t, tH) + 2 * pad
    im = Image.new('RGBA', (w, h)); ImageDraw.Draw(im).text((pad - l, pad - min(t, tH)), txt, font=f, fill=coul)
    haut_cap = pad + (tH - min(t, tH))
    if penche:
        im = im.transform(im.size, Image.AFFINE, (1, penche, -penche * (haut_cap + cap), 0, 1, 0), Image.BICUBIC)
    bb = im.getbbox() or (0, 0, 1, 1); im = im.crop((bb[0], 0, bb[2], im.height))
    if larg_max and im.width > larg_max:
        im = im.resize((larg_max, im.height), Image.LANCZOS)     # trop long : on resserre un peu
    return im, haut_cap

def poser(calq, x, y_cap, txt_im, haut_cap, centre=False):
    calq.alpha_composite(txt_im, (int(x - (txt_im.width / 2 if centre else 0)), int(y_cap - haut_cap)))

def y1080(y): return y * S + (H - round(Hs * S)) // 2

# lieu + date (haut gauche)
haut = base.copy()
for txt, y in [(CFG['ville'], 41), (CFG['date'], 73)]:
    t, hc = texte(txt.upper(), M8, 16.5 * S, BLANC, larg_max=int(300 * S)); poser(haut, 75 * S, y1080(y), t, hc)

# étiquette + titre (bas)
def etiquette(calq, txt, tag):
    """Écrit txt centré dans l'étiquette rouge ; l'étire vers la droite si le texte est trop long."""
    a = np.array(tag); ys, xs = np.where(a[..., 3] > 20); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    t, hc = texte(txt.upper(), M9, 27 * S, BLANC, larg_max=int(560 * S))
    besoin = t.width + int(95 * S)
    if besoin > x1 - x0:                                   # étire le milieu de l'étiquette
        g, d = x0 + int(60 * S), x1 - int(60 * S)
        mid = cv2.resize(a[y0:y1, g:d], (d - g + besoin - (x1 - x0), y1 - y0), interpolation=cv2.INTER_LINEAR)
        ligne = np.concatenate([a[y0:y1, :g], mid, a[y0:y1, d:]], 1)[:, :W]
        a2 = np.zeros_like(a); a2[y0:y1, :ligne.shape[1]] = ligne; a = a2; x1 = x0 + besoin
    out = Image.fromarray(a); cx = (x0 + x1) / 2 + 4 * S
    poser(out, cx, y1080(1180) , t, hc, centre=True)
    calq.alpha_composite(out)

def couper(titre):
    if '|' in titre: return [s.strip() for s in titre.split('|')][:2]
    mots = titre.split()
    if len(mots) < 3 or texte(titre, M9, 37 * S, NAVY)[0].width <= 640 * S: return [titre]
    best = min(range(1, len(mots)), key=lambda k: abs(len(' '.join(mots[:k])) - len(' '.join(mots[k:]))))
    return [' '.join(mots[:best]), ' '.join(mots[best:])]

bas = base.copy()
etiquette(bas, CFG.get('etiquette', 'ACTUALITÉ'), tag_seul)
lignes = couper(CFG['titre'].upper())
cap = 36 * S
ys = [1232, 1290] if len(lignes) == 2 else [1261]
for ln, y in zip(lignes, ys):
    t, hc = texte(ln, M9, cap, NAVY, larg_max=int(730 * S)); poser(bas, 478 * S, y1080(y), t, hc, centre=True)

h_ = np.array(haut); h_[900:] = 0
h_ = np.concatenate([np.zeros((DESCENTE_HAUT, W, 4), np.uint8), h_[:H - DESCENTE_HAUT]], 0)
b_ = np.array(bas); b_[:900] = 0
Image.fromarray(h_).save(OUT + '/haut.png'); Image.fromarray(b_).save(OUT + '/bas.png')
tout = Image.fromarray(h_); tout.alpha_composite(Image.fromarray(b_)); tout.save(OUT + '/surcouche_modifiee.png')

# « SOURCE : MÉDIA » : l'étiquette rouge seule, après le départ du titre
for k, nom in enumerate(CFG.get('sources', [])):
    c = Image.new('RGBA', (W, H)); etiquette(c, 'SOURCE : ' + nom, tag_seul); c.save(OUT + f'/source_{k}.png')
print('ok')

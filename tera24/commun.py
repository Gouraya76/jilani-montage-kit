"""Outils communs du montage TERA 24 « Ils manifestaient pour leur avenir » (1080x1920, 30 i/s)."""
import json, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
P = BASE + '/polices/'
MONT8, MONT9, MONT9I, MONT7, SORA = P + 'Montserrat-800.ttf', P + 'Montserrat-900.ttf', P + 'Montserrat-900.ttf', P + 'Montserrat-700.ttf', P + 'Montserrat-900.ttf'
ROUGE_T = (200, 16, 30)          # rouge TERA 24 (étiquettes, titre)
ROUGE = (235, 36, 46)
BLANC, NOIR = (255, 255, 255), (8, 8, 12)
JAUNE, VERT = (255, 214, 64), (60, 220, 120)
NAVY = (14, 20, 36)

# ---------------------------------------------------------------- courbes
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)
def eout(p): p = clamp(p); return 1 - (1 - p) ** 3
def ein(p): p = clamp(p); return p ** 3
def back(p, s=1.9):
    p = clamp(p) - 1; return p * p * ((s + 1) * p + s) + 1
def env(t, a, b, fi=0.2, fo=0.2):
    if t < a or t > b: return 0.0
    return min(1.0, (t - a) / fi if fi else 1.0, (b - t) / fo if fo else 1.0)
def lerp(a, b, p): return a + (b - a) * p
def keys(t, kf):
    """Interpolation linéaire (lissée) d'une liste [(t, valeur ou tuple)]."""
    if t <= kf[0][0]: return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t <= t1:
            p = ease((t - t0) / max(t1 - t0, 1e-6))
            if isinstance(v0, tuple): return tuple(lerp(a, b, p) for a, b in zip(v0, v1))
            return lerp(v0, v1, p)
    return kf[-1][1]

# ---------------------------------------------------------------- polices et textes (en cache)
_pol = {}
def police(chemin, taille):
    k = (chemin, taille)
    if k not in _pol: _pol[k] = ImageFont.truetype(chemin, taille)
    return _pol[k]

_txt = {}
def texte_img(txt, taille, couleur=BLANC, contour=8, relief=0, coul_relief=(90, 10, 16), chemin=MONT9, ombre=True, reflet=True):
    """Texte RGBA avec contour, extrusion 3D, reflet et ombre portée."""
    k = (txt, taille, couleur, contour, relief, coul_relief, chemin, ombre, reflet)
    if k in _txt: return _txt[k]
    f = police(chemin, taille)
    l, t, r, b = f.getbbox(txt, stroke_width=contour)
    w, h = r - l + relief + 70, b - t + relief + 70
    im = Image.new('RGBA', (w, h)); ox, oy = 35 - l, 35 - t
    if ombre:
        sh = Image.new('RGBA', (w, h)); ds = ImageDraw.Draw(sh)
        ds.text((ox + relief + 8, oy + relief + 14), txt, font=f, fill=(0, 0, 0, 180), stroke_width=contour, stroke_fill=(0, 0, 0, 180))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    for i in range(relief, 0, -1):
        c = tuple(int(v * (0.5 + 0.5 * (1 - i / max(relief, 1)))) for v in coul_relief)
        d.text((ox + i, oy + i), txt, font=f, fill=c + (255,), stroke_width=contour, stroke_fill=(6, 4, 8, 255))
    d.text((ox, oy), txt, font=f, fill=tuple(couleur) + (255,), stroke_width=contour, stroke_fill=(6, 4, 8, 255))
    if relief and reflet:
        m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((ox, oy), txt, font=f, fill=255)
        g = np.zeros((h, w), np.float32); hh = b - t
        ys = np.arange(h)[:, None]
        g[:] = np.clip(1 - (ys - oy) / (0.5 * hh), 0, 1) * 85
        lum = Image.new('RGBA', (w, h), (255, 255, 255, 0))
        lum.putalpha(Image.fromarray(np.minimum(np.array(m), g).astype(np.uint8)))
        im = Image.alpha_composite(im, lum)
    _txt[k] = im
    return im

def bandeau(txt, taille, fond, encre, chemin=MONT8, padx=16, pady=8, ajust=None):
    """Étiquette rectangulaire pleine (style TERA 24)."""
    f = police(chemin, taille); l, t, r, b = f.getbbox(txt)
    w = (ajust or (r - l + 2 * padx)); h = b - t + 2 * pady
    im = Image.new('RGBA', (w, h), tuple(fond) + (255,)); d = ImageDraw.Draw(im)
    d.text(((w - (r - l)) // 2 - l, pady - t), txt, font=f, fill=tuple(encre) + (255,))
    return im

def pastille(txt, taille, fond, encre, chemin=MONT8, pad=(24, 12), rayon=None, bord=None):
    f = police(chemin, taille); l, t, r, b = f.getbbox(txt)
    w, h = r - l + 2 * pad[0], b - t + 2 * pad[1]
    im = Image.new('RGBA', (w + 8, h + 8)); d = ImageDraw.Draw(im)
    fill = tuple(fond) if len(fond) == 4 else tuple(fond) + (255,)
    d.rounded_rectangle([4, 4, 4 + w, 4 + h], rayon if rayon is not None else h // 2, fill=fill, outline=bord, width=4 if bord else 0)
    d.text((4 + pad[0] - l, 4 + pad[1] - t), txt, font=f, fill=tuple(encre) + (255,))
    return im

# ---------------------------------------------------------------- composition
def coller(fond, img, cx, cy, echelle=1.0, alpha=1.0, angle=0.0):
    """Colle une image RGBA centrée en (cx, cy) sur un tableau float RGB (échelle, opacité, rotation)."""
    if alpha <= 0.01 or echelle <= 0.01 or img is None: return
    a = np.asarray(img).astype(np.float32) if not isinstance(img, np.ndarray) else img.astype(np.float32)
    if echelle != 1.0 or angle:
        h, w = a.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, echelle)
        c, s = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        a = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    h, w = a.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(fond.shape[1], x0 + w), min(fond.shape[0], y0 + h)
    if xa >= xb or ya >= yb: return
    sub = a[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4] / 255.0 * alpha
    if fond.shape[2] == 4:
        fond[ya:yb, xa:xb, :3] = fond[ya:yb, xa:xb, :3] * (1 - al) + sub[..., :3] * al
        fond[ya:yb, xa:xb, 3:4] = np.maximum(fond[ya:yb, xa:xb, 3:4], sub[..., 3:4] * alpha)
        return
    fond[ya:yb, xa:xb] = fond[ya:yb, xa:xb] * (1 - al) + sub[..., :3] * al

def coller_coin(fond, img, x, y, alpha=1.0):
    """Colle une image RGBA par son coin haut gauche."""
    a = np.asarray(img); coller(fond, a, x + a.shape[1] / 2, y + a.shape[0] / 2, 1.0, alpha)

def calque(w=W, h=H): return Image.new('RGBA', (w, h))

def appliquer(fond, cal, alpha=1.0, x=0, y=0):
    a = np.asarray(cal).astype(np.float32)
    m = a[..., 3] > 0
    if not m.any(): return
    ys, xs = np.where(m); ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = a[ya:yb, xa:xb]; al = sub[..., 3:4] / 255.0 * alpha
    Y0, X0 = ya + y, xa + x
    Y1, X1 = min(fond.shape[0], Y0 + sub.shape[0]), min(fond.shape[1], X0 + sub.shape[1])
    if Y0 >= Y1 or X0 >= X1: return
    sub, al = sub[:Y1 - Y0, :X1 - X0], al[:Y1 - Y0, :X1 - X0]
    fond[Y0:Y1, X0:X1] = fond[Y0:Y1, X0:X1] * (1 - al) + sub[..., :3] * al

def lueur(cal, rayon=14, force=1.6):
    g = cal.filter(ImageFilter.GaussianBlur(rayon))
    a = np.asarray(g).astype(np.float32); a[..., 3] = np.minimum(255, a[..., 3] * force)
    return Image.alpha_composite(Image.fromarray(a.astype(np.uint8)), cal)

def perspective_img(img, ax=0.0, ay=0.0, f=1400.0):
    """Rotation 3D (degrés autour de X puis Y) d'une image RGBA (np float) autour de son centre ; retourne une image de même taille + marge."""
    h, w = img.shape[:2]
    ax, ay = math.radians(ax), math.radians(ay)
    pts = []
    for (x, y) in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        y2, z2 = y * math.cos(ax), y * math.sin(ax)
        x3, z3 = x * math.cos(ay) + z2 * math.sin(ay), -x * math.sin(ay) + z2 * math.cos(ay)
        s = f / (f + z3); pts.append((x3 * s, y2 * s))
    m = 0.25
    ow, oh = int(w * (1 + 2 * m)), int(h * (1 + 2 * m))
    dst = np.float32([(ow / 2 + x, oh / 2 + y) for x, y in pts])
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), dst)
    return cv2.warpPerspective(img, M, (ow, oh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

def flou_dir(img, longueur, horizontal=True):
    L = max(1, int(longueur))
    if L < 3: return img
    k = np.zeros((L, L), np.float32)
    if horizontal: k[L // 2, :] = 1
    else: k[:, L // 2] = 1
    small = cv2.resize(img, (W // 2, H // 2)); small = cv2.filter2D(small, -1, k / k.sum())
    return cv2.resize(small, (W, H))

def flou_radial(img, force, cx=540, cy=960):
    acc = np.zeros_like(img); n = 6
    for k in range(n):
        s = 1 + force * k / n
        M = cv2.getRotationMatrix2D((cx, cy), 0, s); acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n

def glitch(img, t, force=1.0):
    rng = np.random.default_rng(int(t * 1000))
    out = img.copy()
    for _ in range(int(14 * force)):
        y = rng.integers(0, H - 60); h = rng.integers(8, 90); dx = int(rng.integers(-120, 120) * force)
        out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    sh = int(18 * force)
    out[..., 0] = np.roll(out[..., 0], sh, axis=1); out[..., 2] = np.roll(out[..., 2], -sh, axis=1)
    return out

def fond_sombre(img, k=0.35):
    small = cv2.resize(img, (W // 8, H // 8)); small = cv2.GaussianBlur(small, (0, 0), 6)
    return cv2.resize(small, (W, H)) * k

def gris(img, q=1.0):
    g = img.mean(2, keepdims=True)
    return img * (1 - q) + g * q

# ---------------------------------------------------------------- dessins (flèches, cercles, étiquettes)
def fleche(d, x0, y0, x1, y1, p, coul, ep=12, courbe=0.25):
    if p <= 0: return
    mx, my = (x0 + x1) / 2 - (y1 - y0) * courbe, (y0 + y1) / 2 + (x1 - x0) * courbe
    pts = [((1 - s) ** 2 * x0 + 2 * (1 - s) * s * mx + s * s * x1, (1 - s) ** 2 * y0 + 2 * (1 - s) * s * my + s * s * y1) for s in np.linspace(0, min(max(p, 0.02), 1.0), 40)]
    d.line(pts, fill=coul, width=ep, joint='curve')
    if p > 0.8:
        (xa, ya), (xb, yb) = pts[-4], pts[-1]
        a = math.atan2(yb - ya, xb - xa); L = ep * 3.2
        d.polygon([(xb + math.cos(a) * L * .6, yb + math.sin(a) * L * .6), (xb + math.cos(a + 2.5) * L, yb + math.sin(a + 2.5) * L), (xb + math.cos(a - 2.5) * L, yb + math.sin(a - 2.5) * L)], fill=coul)

def cercle(d, cx, cy, r, p, coul, ep=12, ry=None):
    if p <= 0: return
    ry = ry or r * 0.9
    d.arc([cx - r, cy - ry, cx + r, cy + ry], -100, -100 + 370 * eout(p), fill=coul, width=ep)

def etiquette(cal, txt, cx, cy, p, fond=ROUGE, coul=BLANC, taille=50):
    if p <= 0: return
    f = police(MONT9, taille); l, t, r, b = f.getbbox(txt)
    w, h = r - l + 50, b - t + 30
    im = Image.new('RGBA', (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 10 + w, 10 + h], radius=12, fill=tuple(fond) + (245,), outline=(255, 255, 255, 255), width=4)
    d.text((10 + 25 - l, 10 + 15 - t), txt, font=f, fill=coul)
    s = back(p) if p < 1 else 1
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
    cal.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

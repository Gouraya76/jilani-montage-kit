"""Montage automatique 1080x1920 (TERA 24 actu / MIKAGE FILM films) à partir d'un projet.json.

    python3 montage.py DOSSIER plan       -> chronologie.json + chronologie.txt + mix.wav (voix + son des scènes)
    python3 montage.py DOSSIER apercu     -> apercu/planche_*.jpg (1 image toutes les 2 s, AVANT le rendu complet)
    python3 montage.py DOSSIER rendu      -> montage.mp4 (4 morceaux en parallèle, puis encodage 2 passes 8000k)

projet.json (voir CONSIGNES.md pour un exemple complet) :
{
  "compte": "tera24" | "c1news" | "mikage",   (c1news = même style actu que tera24, surcouche C1 NEWS)
  "surcouche": {...}                      (tera24 : textes du modèle, voir surcouche.py)
  "accroche": "IL N'AURAIT JAMAIS DÛ OUVRIR CETTE PORTE",   (mikage : gros texte en haut, permanent)
  "titre_film": "INCEPTION (2010)",                          (mikage : sous l'image)
  "sous_titres": true|false               (défaut : true pour mikage, false pour tera24)
  "blocs": [
    {"type": "voix", "phrases": ["...", "..."], "visuels": [VISUEL, ...], "ecran": ["...", "..."] (facultatif : texte des sous-titres si différent)},
    {"type": "scene", "src": "ext/film.mp4", "debut": 12.0, "fin": 31.5, "mention": "EXTRAIT : ..."}
  ]
}
VISUEL = {"src": "ext/x.mp4", "debut": 3.4, "fin": 9.9, "source": "BFMTV", "crop": [y0, y1, x0, x1], "mode": "carte"|"plein", "poids": 1}
       | {"src": "photos/p.jpg", "source": "AUTEUR / CC BY-SA 4.0", "mode": "plein"|"carte", "mouv": "droite"}
Bloc "voix" : les phrases sont lues l'une après l'autre, les visuels se partagent la durée du bloc (selon "poids").
Bloc "scene" : l'extrait passe AVEC SON SON D'ORIGINE, sans voix off.
TERA 24 : « SOURCE : <source> » s'affiche en bas à la place du titre (après 5 s) ; les logos des médias
sont effacés automatiquement (logos.py). Visuel : "logo": false pour ne rien effacer, "masquer": [[x0,y0,x1,y1]] en plus.
"""
import json, os, subprocess, sys, re
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
import logos

ICI = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1].rstrip('/') + '/'
P = json.load(open(D + 'projet.json'))
COMPTE = P.get('compte', 'tera24')
TERA = COMPTE in ('tera24', 'c1news')     # comptes d'actu (même fabrication)
C1 = COMPTE == 'c1news'
SOUS_TITRES = P.get('sous_titres', not TERA)
FONDU = 0.5
PAUSE, PAUSE_BLOC, ENTREE, QUEUE = 0.38, 0.2, 0.25, 0.35
IMAGES_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.bmp')


def chemin(src): return src if src.startswith('/') else D + src


def source_de(v):
    """Nom du média affiché « SOURCE : … » (champ "source", sinon la mention sans « IMAGES : »)."""
    s = v.get('source') or v.get('mention') or ''
    return re.sub(r'^\s*(IMAGES?|EXTRAITS?|PHOTOS?|VIDÉOS?|VIDEOS?)\s*:\s*', '', s, flags=re.I).strip()


def sources_du_projet():
    out = []
    for b in P['blocs']:
        for v in (b.get('visuels', []) if b['type'] == 'voix' else [b]):
            s = source_de(v)
            if s and s not in out: out.append(s)
    return out


# ================================================================ chronologie
def chronologie():
    durees = json.load(open(D + 'voix/durees.json'))
    t, k, plans, phrases = 0.0, 0, [], []
    for bi, b in enumerate(P['blocs']):
        t0 = t
        if b['type'] == 'voix':
            t += ENTREE
            ecran = b.get('ecran', b['phrases'])      # texte affiché en sous-titre (ex. « 1972 » au lieu de « mille neuf cent… »)
            for j, ph in enumerate(b['phrases']):
                phrases.append({'i': k, 'debut': round(t, 3), 'fin': round(t + durees[k], 3), 'texte': ph, 'ecran': ecran[j], 'bloc': bi})
                t += durees[k] + PAUSE; k += 1
            t += QUEUE - PAUSE
            vis = b['visuels']; n = len(b['phrases'])
            if len(vis) == n and n > 1 and not any('poids' in v for v in vis):
                # autant de visuels que de phrases : chaque visuel colle à SA phrase (coupe au milieu de la pause)
                ph = phrases[-n:]; bornes = [t0] + [(ph[j]['fin'] + ph[j + 1]['debut']) / 2 for j in range(n - 1)] + [t]
            else:
                pds = [v.get('poids', 1) for v in vis]; tot = sum(pds); cum = [sum(pds[:j]) for j in range(len(pds) + 1)]
                bornes = [t0 + (t - t0) * c / tot for c in cum]
            for j, v in enumerate(vis):
                plans.append({'a': round(bornes[j], 3), 'b': round(bornes[j + 1], 3), 'v': v, 'scene': False, 'bloc': bi})
        else:
            L = b['fin'] - b['debut']
            plans.append({'a': round(t, 3), 'b': round(t + L, 3), 'v': b, 'scene': True, 'bloc': bi})
            t += L
    total = round(t + 0.4, 3)
    plans[-1]['b'] = total
    for i, p in enumerate(plans):
        p['fondu_avant'] = 0 if i == 0 or p['scene'] or plans[i - 1]['scene'] else FONDU
        p['fondu_apres'] = 0 if i + 1 == len(plans) or p['scene'] or plans[i + 1]['scene'] else FONDU
    return {'duree': total, 'plans': plans, 'phrases': phrases}


def lufs(fichier):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', fichier, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)
    return float(m[-1]) if m else -20.0


def faire_plan():
    C = chronologie()
    json.dump(C, open(D + 'chronologie.json', 'w'), ensure_ascii=False, indent=1)
    with open(D + 'chronologie.txt', 'w') as f:
        f.write(f'DURÉE TOTALE {C["duree"]:.2f} s\n\n=== PLANS (ce qu\'on voit)\n')
        for p in C['plans']:
            v = p['v']; extra = f'[{v.get("debut", "")}-{v.get("fin", "")}]' if 'debut' in v else ''
            f.write(f'{p["a"]:7.2f} -> {p["b"]:7.2f}  {"SCÈNE (son d origine)" if p["scene"] else "voix"}  {v["src"]} {extra}  {v.get("source") or v.get("mention", "")}\n')
        f.write('\n=== PHRASES (ce qu\'on entend)\n')
        for ph in C['phrases']: f.write(f'{ph["debut"]:7.2f} -> {ph["fin"]:7.2f}  {ph["texte"]}\n')
    # ---- son : voix (ramenée à -16 LUFS) + son d'origine des scènes (ramené à -17 LUFS)
    os.makedirs(D + 'tmp', exist_ok=True)
    entrees, filtres, n = [], [], 0
    for ph in C['phrases']:
        w = f'{D}voix/fit{ph["i"]:02d}.wav'; g = -16 - lufs(w); ms = int(ph['debut'] * 1000)
        entrees += ['-i', w]; filtres.append(f'[{n}]aformat=channel_layouts=stereo,volume={g:.2f}dB,adelay={ms}:all=1[a{n}]'); n += 1
    for j, p in enumerate(C['plans']):
        if not p['scene']: continue
        v = p['v']; L = v['fin'] - v['debut']; w = f'{D}tmp/scene{j}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(v['debut']), '-t', str(L), '-i', chemin(v['src']), '-vn', '-ac', '2', '-ar', '44100', w], check=True)
        g = min(12, (-17 if TERA else -15) - lufs(w)) * v.get('volume', 1.0); ms = int(p['a'] * 1000)
        entrees += ['-i', w]
        filtres.append(f'[{n}]volume={g:.2f}dB,afade=t=in:d=0.08,afade=t=out:st={max(0, L - 0.25):.2f}:d=0.25,adelay={ms}:all=1[a{n}]'); n += 1
    filtres.append(''.join(f'[a{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0,apad=whole_dur={C["duree"]},atrim=0:{C["duree"]}[o]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *entrees, '-filter_complex', ';'.join(filtres), '-map', '[o]', '-ar', '44100', '-ac', '2', '-c:a', 'pcm_f32le', D + 'tmp/premix.wav'], check=True)
    # volume final : -14 LUFS (mesuré, puis gain fixe) + limiteur à -2 dBFS (pas de saturation, même après l'encodage AAC)
    g = -14 - lufs(D + 'tmp/premix.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D + 'tmp/premix.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:attack=3:release=60:level=false',
                    '-ar', '44100', '-ac', '2', D + 'mix.wav'], check=True)
    print(f'son : {lufs(D + "mix.wav"):.1f} LUFS')
    # logos des médias : détection une fois ici (gardée en cache à côté de chaque vidéo)
    vus = set()
    for b in P['blocs']:
        for v in (b.get('visuels', []) if b['type'] == 'voix' else [b]):
            if v.get('logo', True) and not v['src'].lower().endswith(IMAGES_EXT) and v['src'] not in vus:
                vus.add(v['src']); z, _ = logos.zones(chemin(v['src'])); print(f'logo {v["src"]} : {z if z else "aucun"}')
    if TERA and P.get('surcouche'):
        json.dump(dict(P['surcouche'], sources=sources_du_projet()), open(D + 'tmp/surcouche.json', 'w'), ensure_ascii=False)
        subprocess.run([sys.executable, ICI + ('/surcouche_c1news.py' if C1 else '/surcouche.py'), D + 'tmp/surcouche.json', D], check=True)
    print(open(D + 'chronologie.txt').read())
    print('PLAN OK -> chronologie.txt, mix.wav')


# ================================================================ images
class Lecteur:
    """Lit un fichier vidéo en avançant (rapide), ne recherche que si on recule ou saute loin."""
    def __init__(s, v):
        src = chemin(v['src']); s.cap = cv2.VideoCapture(src); s.fps = s.cap.get(cv2.CAP_PROP_FPS) or 25.0
        s.n = int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 10 ** 9; s.pos = -1; s.img = None; s.crop = v.get('crop')
        # logos des médias (BFM, Le Parisien…) : détectés automatiquement puis effacés (voir logos.py)
        s.zones, s.masque = logos.zones(src) if v.get('logo', True) else ([], None)
        s.masquer = [list(r) for r in v.get('masquer', [])]   # rectangles du projet : toujours effacés en entier
    def image(s, ts):
        i = max(0, min(s.n - 1, int(ts * s.fps)))
        if i != s.pos:
            if i < s.pos or i > s.pos + 90 or s.img is None:
                s.cap.set(cv2.CAP_PROP_POS_FRAMES, i); s.pos = i - 1
            while s.pos < i:
                ok, f = s.cap.read()
                if not ok: s.pos = i; break
                s.pos += 1; s.img = f
            if s.img is None: s.img = np.zeros((1080, 1920, 3), np.uint8)
            f = logos.effacer(s.img, s.zones, s.masque) if s.zones else s.img
            if s.masquer: f = logos.effacer(f, s.masquer)
            f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            if s.crop: y0, y1, x0, x1 = s.crop; f = f[y0:y1, x0:x1]
            s.rgb = f.astype(np.float32)
        return s.rgb


def couvrir(im, z=1.0, cx=0.5, cy=0.5):
    h, w = im.shape[:2]; s = max(W / w, H / h) * z; cw, ch = W / s, H / s
    x0 = clamp(cx * w - cw / 2, 0, w - cw); y0 = clamp(cy * h - ch / 2, 0, h - ch)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def carte(fr, u, largeur=None):
    """Image 16:9 (ou autre) en carte centrée sur fond flou de la même image."""
    largeur = largeur or (1040 if TERA else 1080)
    h, w = fr.shape[:2]
    ratio = 1.45 if TERA else 1.34     # 16:9 -> recadré (1,45:1 actu, 4:3 films) pour remplir davantage l'écran
    if w > h * ratio:
        m = int((w - h * ratio) / 2); fr = fr[:, m:w - m]; h, w = fr.shape[:2]
    pt = cv2.resize(fr, (max(8, w // 12), max(8, h // 12)), interpolation=cv2.INTER_AREA)
    bg = couvrir(cv2.GaussianBlur(pt, (0, 0), 2.5), 1.0) * 0.42
    cw = int(largeur * lerp(1.0, 1.035, u)); ch = int(cw * h / w)
    if ch > H * 0.8: ch = int(H * 0.8); cw = int(ch * w / h)
    c = cv2.resize(fr, (cw, ch), interpolation=cv2.INTER_CUBIC)
    y0, x0 = 960 - ch // 2, 540 - cw // 2
    ya, yb, xa, xb = max(0, y0), min(H, y0 + ch), max(0, x0), min(W, x0 + cw)
    bg[min(H, ya + 18):min(H, yb + 18), xa:xb] *= 0.5
    bg[ya:yb, xa:xb] = c[ya - y0:yb - y0, xa - x0:xb - x0]
    return bg


_photos = {}
def photo(src):
    if src not in _photos:
        im = cv2.cvtColor(cv2.imread(chemin(src)), cv2.COLOR_BGR2RGB).astype(np.float32)
        h, w = im.shape[:2]; s = min(1.0, max(W * 1.3 / w, H * 1.3 / h, 1100 / w))
        _photos[src] = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA) if s < 1 else im
    return _photos[src]


MOUV = ['droite', 'zoom_in', 'gauche', 'haut', 'zoom_out', 'bas']
def image_photo(v, u, idx):
    im = photo(v['src'])
    if v.get('mode') == 'carte': return carte(im, u)
    mv = v.get('mouv', MOUV[idx % len(MOUV)]); z, cx, cy = 1.0, 0.5, 0.5
    if mv == 'droite': cx = lerp(0.4, 0.6, u); z = 1.25
    elif mv == 'gauche': cx = lerp(0.6, 0.4, u); z = 1.25
    elif mv == 'haut': cy = lerp(0.583, 0.417, u); z = 1.2
    elif mv == 'bas': cy = lerp(0.417, 0.583, u); z = 1.2
    elif mv == 'zoom_in': z = lerp(1.0, 1.22, u)
    elif mv == 'zoom_out': z = lerp(1.22, 1.0, u)
    return couvrir(im, z, cx, cy)


C = None; LECT = {}
def lecteur(i):
    if i not in LECT:
        for k in [k for k in LECT if abs(k - i) > 1]: LECT.pop(k).cap.release()
        LECT[i] = Lecteur(C['plans'][i]['v'])
    return LECT[i]


def rendu_plan(i, t):
    p = C['plans'][i]; v = p['v']
    a0, b0 = p['a'] - p['fondu_avant'] / 2, p['b'] + p['fondu_apres'] / 2
    u = clamp((t - a0) / max(b0 - a0, 1e-3))
    if v['src'].lower().endswith(IMAGES_EXT): return image_photo(v, u, i)
    L = b0 - a0; s0, s1 = v.get('debut', 0.0), v.get('fin', 1e9)
    vit = 1.0 if p['scene'] else min(1.0, (s1 - s0) / L)
    fr = lecteur(i).image(min(s1 - 0.04, s0 + (t - a0) * vit))
    h, w = fr.shape[:2]
    mode = v.get('mode', 'plein' if h > w * 1.6 else 'carte')
    return couvrir(fr, lerp(1.0, 1.06, u)) if mode == 'plein' else carte(fr, u)


def fond(t):
    pl = C['plans']
    for i, p in enumerate(pl):
        if p['a'] <= t < p['b'] or i == len(pl) - 1:
            f = rendu_plan(i, t)
            if p['fondu_avant'] and t < p['a'] + FONDU / 2:
                q = 0.5 + (t - p['a']) / FONDU; f = rendu_plan(i - 1, t) * (1 - q) + f * q
            elif p['fondu_apres'] and t > p['b'] - FONDU / 2:
                q = 0.5 - (p['b'] - t) / FONDU; f = f * (1 - q) + rendu_plan(i + 1, t) * q
            return f, p


# ================================================================ habillage
def _mention(txt):
    fo = police(MONT8, 20); l, t, r, b = fo.getbbox(txt)
    im = Image.new('RGBA', (r - l + 24, 32), (0, 0, 0, 130)); ImageDraw.Draw(im).text((12 - l, (32 - (b - t)) // 2 - t), txt, font=fo, fill=(255, 255, 255, 235))
    return np.asarray(im).astype(np.float32)
_mentions = {}
def mention(txt):
    if txt not in _mentions: _mentions[txt] = _mention(txt)
    return _mentions[txt]


def np_img(im): return np.asarray(im).astype(np.float32)


def lignes(txt, fo, largeur):
    mots, out, cur = txt.split(), [], ''
    for m in mots:
        if cur and fo.getlength(cur + ' ' + m) > largeur: out.append(cur); cur = m
        else: cur = (cur + ' ' + m).strip()
    return out + [cur]


def bloc_texte(txt, taille, couleur=BLANC, largeur=980, contour=7):
    ls = lignes(txt, police(MONT9, taille), largeur - 80)
    ims = [texte_img(l, taille, couleur, contour=contour) for l in ls]
    h = sum(i.height for i in ims) - 40 * (len(ims) - 1); w = max(i.width for i in ims)
    out = Image.new('RGBA', (w, h)); y = 0
    for i in ims: out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height - 40
    return np_img(out)


def morceaux_sous_titres():
    out = []
    for ph in C['phrases']:
        mots = re.sub(r"\s+([?!:;»])", r"\1", ph.get('ecran', ph['texte'])).replace('«', '').replace('»', '').split(); grp, cur = [], []
        for m in mots:
            cur.append(m)
            if len(cur) >= 3 or len(' '.join(cur)) >= 15 or m[-1] in '.,!?:;…': grp.append(' '.join(cur)); cur = []
        if cur: grp.append(' '.join(cur))
        poids = [len(g) + 3 for g in grp]; tot = sum(poids); acc = 0; d = ph['fin'] - ph['debut']
        for g, p in zip(grp, poids):
            out.append((ph['debut'] + d * acc / tot, ph['debut'] + d * (acc + p) / tot, g.upper())); acc += p
    return out


def preparer_habillage():
    global HAUT, BAS_ELTS, LOGO, ABO, VIG, GRAIN, ACCROCHE, TITRE_FILM, ST, CTA_T, SOURCES
    CTA_T = C['phrases'][-1]['debut'] if C['phrases'] else C['duree'] - 3
    if TERA:
        HAUT = np_img(Image.open(D + 'haut.png')) if os.path.exists(D + 'haut.png') else None
        if os.path.exists(D + 'bas.png'):
            b = np_img(Image.open(D + 'bas.png')); ys = np.where(b[..., 3].max(1) > 8)[0]; y0, y1 = ys.min(), ys.max() + 1
            COUPE = 1393 if C1 else 1724     # étiquette puis titre, qui entrent l'un après l'autre
            BAS_ELTS = [(b[a:c].copy(), a) for a, c in zip([y0, COUPE, y1], [COUPE, y1]) if c > a]
        else: BAS_ELTS = []
        SOURCES = {}
        for k, nom in enumerate(sources_du_projet()):
            if os.path.exists(D + f'source_{k}.png'):
                b = np_img(Image.open(D + f'source_{k}.png')); ys = np.where(b[..., 3].max(1) > 8)[0]
                if len(ys): SOURCES[nom] = (b[ys.min():ys.max() + 1].copy(), int(ys.min()))
        if C1:
            lg = Image.open(BASE + '/c1news_logo.png').convert('RGBA')
            LOGO = np_img(lg.resize((520, round(lg.height * 520 / lg.width)), Image.LANCZOS))
            ABO = np_img(texte_img('ABONNE-TOI À C1 NEWS', 58, contour=6))
        else:
            LOGO = np_img(Image.open(BASE + '/logo_rond.png').convert('RGBA').resize((380, 380), Image.LANCZOS))
            ABO = np_img(texte_img('ABONNE-TOI À TERA 24', 58, contour=6))
    else:
        ACCROCHE = bloc_texte(P['accroche'].upper(), 70) if P.get('accroche') else None
        TITRE_FILM = np_img(pastille(P['titre_film'].upper(), 40, (255, 214, 64), (10, 10, 12))) if P.get('titre_film') else None
        ABO = np_img(pastille('ABONNE-TOI POUR PLUS DE SCÈNES CULTES', 40, (235, 36, 46), (255, 255, 255)))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    VIG = np.clip(1.08 - 0.5 * r ** 2, 0.4, 1)[..., None]
    GRAIN = [np.random.default_rng(i).normal(0, 5, (H // 2, W // 2)).astype(np.float32) for i in range(6)]
    ST = morceaux_sous_titres() if SOUS_TITRES else []


def titre_bas(f, t):
    if t > 5.0: return
    for k, (im, y) in enumerate(BAS_ELTS):
        p = eout((t + 0.12 - 0.07 * k) / 0.34); q = ein((t - 4.72 - 0.04 * k) / 0.22) if t > 4.72 else 0
        if p <= 0 or q >= 1: continue
        coller_coin(f, im, int(-(1 - p) * (W + 80) - q * (W + 80)), y)


def etiquette_source(f, t, p):
    """« SOURCE : BFMTV » à l'endroit du titre, une fois le titre parti (t > 5 s).
    Glisse depuis la gauche quand le média change, reste en place tant que c'est le même média."""
    if t < 5.0 or t > CTA_T: return
    nom = source_de(p['v'])
    if nom not in SOURCES: return
    debut = p['a']
    for q in reversed([q for q in C['plans'] if q['a'] < p['a']]):     # même média juste avant : pas de nouvelle entrée
        if source_de(q['v']) != nom: break
        debut = q['a']
    im, y = SOURCES[nom]
    q = eout((t - max(5.0, debut)) / 0.3) * (1 - ein((t - (CTA_T - 0.25)) / 0.25))
    if q > 0: coller_coin(f, im, int(-(1 - q) * 560), y)


_st_cache = {}
def sous_titre(f, t, y):
    for a, b, g in ST:
        if a <= t < b:
            if g not in _st_cache:
                im = texte_img(g, 72, BLANC, contour=8)
                if im.width > 1060: im = im.resize((1060, int(im.height * 1060 / im.width)), Image.LANCZOS)   # jamais hors de l'écran
                _st_cache[g] = np_img(im)
            p = eout((t - a) / 0.12); coller(f, _st_cache[g], 540, y, lerp(0.85, 1.0, p), 1.0)
            return


def image(n):
    t = n / FPS
    f, p = fond(t)
    v = p['v']
    if TERA:
        g = f.mean(2, keepdims=True); f = (g + (f - g) * 0.88) * 0.96
        f = f * VIG + cv2.resize(GRAIN[n % 6], (W, H))[..., None]
        if HAUT is not None: coller_coin(f, HAUT, 0, 0)
        titre_bas(f, t)
        etiquette_source(f, t, p)
        if SOUS_TITRES and t > 5.0: sous_titre(f, t, 1500)
        if t > CTA_T:
            q = clamp((t - CTA_T) / 0.8); f *= (1 - 0.45 * q)
            coller(f, LOGO, 540, 900, lerp(0.9, 1.0, eout(q)), q)
            coller(f, ABO, 540, 1200, 1.0, clamp((t - CTA_T - 0.6) / 0.8))
    else:
        f = f * (0.85 + 0.15 * VIG)
        if ACCROCHE is not None: coller(f, ACCROCHE, 540, 380, 1.0, 1.0)
        if v.get('mention'): m = mention(v['mention']); coller_coin(f, m, W - 30 - m.shape[1], 1372, 0.92)
        if t > CTA_T: coller(f, ABO, 540, 1440, lerp(0.8, 1.0, back(clamp((t - CTA_T) / 0.4))), clamp((t - CTA_T) / 0.3))
        elif TITRE_FILM is not None: coller(f, TITRE_FILM, 540, 1440, 1.0, 1.0)
        if SOUS_TITRES and not p['scene']: sous_titre(f, t, 1580)
    if t < 0.25: f *= clamp(t / 0.25) * 0.6 + 0.4
    if t > C['duree'] - 0.5: f *= clamp((C['duree'] - t) / 0.5)
    return np.clip(f, 0, 255).astype(np.uint8)


def ouvrir():
    global C
    C = json.load(open(D + 'chronologie.json')); preparer_habillage()


if __name__ == '__main__':
    act = sys.argv[2]
    if act == 'plan': faire_plan()
    elif act == 'partie':
        ouvrir(); a, b, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for n in range(a, b): pr.stdin.write(image(n).tobytes())
        pr.stdin.close(); pr.wait()
    elif act == 'apercu':
        ouvrir(); os.makedirs(D + 'apercu', exist_ok=True)
        pas = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
        ts = list(np.arange(0.5, C['duree'], pas)); vign = []
        for t in ts:
            im = Image.fromarray(image(int(t * FPS))).resize((270, 480)); ImageDraw.Draw(im).text((8, 6), f'{t:.1f}s', fill=(255, 255, 0), font=police(MONT9, 26)); vign.append(im)
        for k in range(0, len(vign), 12):
            pl = Image.new('RGB', (270 * 6, 480 * 2))
            for j, im in enumerate(vign[k:k + 12]): pl.paste(im, ((j % 6) * 270, (j // 6) * 480))
            pl.save(f'{D}apercu/planche_{k // 12:02d}.jpg', quality=80)
        print('APERÇU OK ->', D + 'apercu/')
    elif act == 'rendu':
        ouvrir(); N = int(round(C['duree'] * FPS)); R = D + 'tmp/'
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), D, 'partie', str(k * N // 4), str((k + 1) * N // 4), f'{R}p{k}.mp4']) for k in range(4)]
        for p in ps: p.wait()
        open(R + 'liste.txt', 'w').write(''.join(f"file 'p{k}.mp4'\n" for k in range(4)))
        base = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', R + 'liste.txt']
        subprocess.run(base + ['-c:v', 'libx264', '-preset', 'slow', '-b:v', '8000k', '-pass', '1', '-passlogfile', R + 'pl', '-an', '-f', 'null', '/dev/null'], check=True)
        subprocess.run(base + ['-i', D + 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '8000k', '-pass', '2',
                               '-passlogfile', R + 'pl', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', D + 'montage.mp4'], check=True)
        print('RENDU OK ->', D + 'montage.mp4')

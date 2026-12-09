"""Retire les logos des médias (BFM, Le Parisien, Brut, NO COMMENT…) incrustés dans les extraits vidéo.

    python3 logos.py FICHIER.mp4       -> détecte les zones du logo, écrit FICHIER.logos.json
                                          et FICHIER_sans_logo.jpg (avant / après, à REGARDER)

Détection : un logo est un dessin FIXE dont les contours restent au même endroit pendant toute la vidéo,
alors que l'image derrière change. On cherche ces contours permanents dans le HAUT de l'image
(bande supérieure : c'est là que les chaînes mettent leur logo), puis on les efface (inpainting).
Le montage (montage.py) appelle zones() et effacer() automatiquement pour chaque extrait vidéo.
Dans projet.json, un visuel peut préciser :
    "logo": false                         -> ne rien effacer
    "masquer": [[x0, y0, x1, y1], ...]    -> zones à effacer en plus (pixels de la vidéo d'origine)
"""
import json, os, subprocess, sys
import numpy as np, cv2

VERSION = 6
BANDE = 0.24          # on ne cherche les logos que dans le quart haut de l'image


def _info(src):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                        '-of', 'json', src], capture_output=True, text=True).stdout
    j = json.loads(o); s = j['streams'][0]
    return int(s['width']), int(s['height']), float(j['format'].get('duration') or 10)


def detecter(src, n=60):
    w, h, d = _info(src); hb = int(h * BANDE)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={n / max(d, 1)},crop={w}:{hb}:0:0',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    G = np.frombuffer(raw, np.uint8)[: (len(raw) // (w * hb)) * w * hb].reshape(-1, hb, w).astype(np.float32)
    if len(G) < 8: return [], None
    # Le fond bouge : sa moyenne devient floue. Le logo, lui, ne bouge pas : il reste NET dans la moyenne.
    L = np.abs(cv2.Laplacian(G.mean(0), cv2.CV_32F, ksize=3))
    L[:3] = 0; L[-3:] = 0; L[:, :3] = 0; L[:, -3:] = 0
    seuil = max(28.0, 0.35 * float(np.percentile(L, 99.9)))
    m = (L > seuil).astype(np.uint8)
    k = max(3, w // 110)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k * 2, k * 3), np.uint8))
    m = cv2.dilate(m, np.ones((k, k), np.uint8))
    nb, lab, st, _ = cv2.connectedComponentsWithStats(m)
    rects = []
    for i in range(1, nb):
        x, y, ww, hh, a = st[i]
        if ww < w * 0.03 or hh < h * 0.012 or ww > w * 0.6 or hh > h * 0.15: continue      # trop petit / trop grand
        if ww > hh * 14 or hh > ww * 6: continue                                             # trait fin (bord du cadre)
        dens = (L[y:y + hh, x:x + ww] > seuil).mean()
        if dens < 0.05: continue
        rects.append([x, y, x + ww, y + hh])
    # morceaux voisins plus discrets (ex. le petit « Le » de « Le Parisien ») : seuil plus bas, collés au logo
    if rects:
        m2 = cv2.dilate((L > seuil * 0.45).astype(np.uint8), np.ones((k, k * 2), np.uint8))
        nb2, lab2, st2, _ = cv2.connectedComponentsWithStats(m2)
        for r in rects:
            for _ in range(2):
                x0, y0, x1, y1 = r; e = k * 3
                for i in set(np.unique(lab2[max(0, y0 - e):y1 + e, max(0, x0 - e):x1 + e])) - {0}:
                    x, y, ww, hh, a = st2[i]
                    if ww > w * 0.6 or hh > h * 0.15: continue
                    if not (y0 - k <= y + hh / 2 <= y1 + k): continue          # même ligne que le logo seulement
                    n0, n1 = min(x0, x), max(x1, x + ww); m0, m1 = min(y0, y), max(y1, y + hh)
                    if n1 - n0 <= w * 0.6 and m1 - m0 <= h * 0.15: r[:] = [n0, m0, n1, m1]; x0, y0, x1, y1 = r
    rects = [[int(max(0, x0 - k)), int(max(0, y0 - k)), int(min(w, x1 + k)), int(min(h, y1 + k))] for x0, y0, x1, y1 in rects]
    # masque précis : seulement les traits du logo (un peu épaissis), pas tout le rectangle
    fin = cv2.dilate((L > seuil * 0.35).astype(np.uint8), np.ones((k + 2, k + 2), np.uint8))
    fin = cv2.morphologyEx(fin, cv2.MORPH_CLOSE, np.ones((k * 2, k * 2), np.uint8))
    M = np.zeros((h, w), np.uint8)
    for x0, y0, x1, y1 in rects: M[y0:y1, x0:x1] = fin[y0:y1, x0:x1] * 255
    cs, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cs: cv2.drawContours(M, [cv2.convexHull(c)], -1, 255, -1)     # remplit l'intérieur des lettres
    M = cv2.dilate(M, np.ones((k, k), np.uint8))
    return rects, M


def zones(src):
    """(rectangles, masque précis) pour ce fichier, calculés une fois (FICHIER.logos.json + FICHIER.logos.png)."""
    base = os.path.splitext(src)[0]; cache, png = base + '.logos.json', base + '.logos.png'
    try:
        j = json.load(open(cache))
        if j.get('version') == VERSION and j.get('taille') == os.path.getsize(src):
            return j['zones'], (cv2.imread(png, 0) if j['zones'] else None)
    except Exception: pass
    z, M = detecter(src)
    try:
        json.dump({'version': VERSION, 'taille': os.path.getsize(src), 'zones': z}, open(cache, 'w'))
        if z: cv2.imwrite(png, M)
    except OSError: pass
    return z, (M if z else None)


def masque(shape, rects):
    m = np.zeros(shape[:2], np.uint8)
    for x0, y0, x1, y1 in rects: m[int(y0):int(y1), int(x0):int(x1)] = 255
    return m


def effacer(img, rects, M=None):
    """Efface les zones (image BGR ou RGB uint8). M = masque précis (sinon rectangles pleins).
    Travaille seulement autour des zones : rapide."""
    if not rects: return img
    h, w = img.shape[:2]; out = img.copy()
    for x0, y0, x1, y1 in rects:
        p = 24; a, b, c, d = max(0, int(y0) - p), min(h, int(y1) + p), max(0, int(x0) - p), min(w, int(x1) + p)
        roi = out[a:b, c:d]
        if M is not None and M.shape[:2] == (h, w) and M[int(y0):int(y1), int(x0):int(x1)].any(): mm = M[a:b, c:d].copy()
        else: mm = np.zeros(roi.shape[:2], np.uint8); mm[int(y0) - a:int(y1) - a, int(x0) - c:int(x1) - c] = 255
        s = max(1, int(max(roi.shape[:2]) / 200))      # réduit, efface, puis lisse : pas de traînées
        r2 = cv2.resize(roi, (roi.shape[1] // s, roi.shape[0] // s), interpolation=cv2.INTER_AREA) if s > 1 else roi
        m2 = (cv2.resize(mm, (r2.shape[1], r2.shape[0]), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8) * 255 if s > 1 else mm
        f = cv2.inpaint(r2, m2, 4, cv2.INPAINT_TELEA)
        f = cv2.GaussianBlur(f, (0, 0), 1.2)
        if s > 1: f = cv2.resize(f, (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_LINEAR)
        a3 = cv2.GaussianBlur(cv2.dilate(mm, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 1.5)[..., None]
        out[a:b, c:d] = (roi * (1 - a3) + f * a3).astype(np.uint8)
    return out


if __name__ == '__main__':
    for src in sys.argv[1:]:
        z, M = zones(src); print(src, '->', z if z else 'aucun logo détecté (vérifie quand même l\'aperçu)')
        w, h, d = _info(src); ims = []
        for t in (d * 0.2, d * 0.5, d * 0.8):
            f = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                               capture_output=True).stdout
            if len(f) < w * h * 3: continue
            f = np.frombuffer(f, np.uint8)[:w * h * 3].reshape(h, w, 3)
            av = f[: int(h * 0.3)].copy(); ap = effacer(f, z, M)[: int(h * 0.3)].copy()
            for x0, y0, x1, y1 in z: cv2.rectangle(av, (x0, y0), (x1, y1), (0, 0, 255), 2)
            ims.append(np.hstack([av, ap]))
        if ims:
            o = np.vstack(ims); s = min(1.0, 1600 / o.shape[1])
            cv2.imwrite(os.path.splitext(src)[0] + '_sans_logo.jpg', cv2.resize(o, None, fx=s, fy=s), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print('   aperçu (gauche = avant, droite = après) :', os.path.splitext(src)[0] + '_sans_logo.jpg')

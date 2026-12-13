"""Contrôle qualité COMPLET de montage.mp4 (à lancer en arrière-plan, ~3-5 min).

    python3 qa.py DOSSIER

Écrit DOSSIER/qa/rapport.txt et DOSSIER/qa/planche_*.jpg (1 image par seconde, numérotée), puis affiche le rapport.
Vérifie : texte entendu (Whisper) vs texte prévu, mots douteux, débit, silences, volume (LUFS), crêtes,
écrans noirs, images figées, durée, et ce qu'on voit pendant chaque phrase (pour le contrôle image <-> voix).
"""
import json, os, re, subprocess, sys, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = sys.argv[1].rstrip('/') + '/'
V = D + 'montage.mp4'; Q = D + 'qa/'; os.makedirs(Q, exist_ok=True)
P = json.load(open(D + 'projet.json')); C = json.load(open(D + 'chronologie.json'))
TERA = P.get('compte', 'tera24') in ('tera24', 'c1news')
L, ALERTES = [], []
def dire(s=''): L.append(s); print(s, flush=True)
def alerte(s): ALERTES.append(s); dire('  !!! ' + s)
def norm(w): return re.sub(r"[^a-z0-9àâäéèêëîïôöùûüçœ]", "", w.lower())
U = 'zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize'.split()
DIZ = {2: 'vingt', 3: 'trente', 4: 'quarante', 5: 'cinquante', 6: 'soixante', 8: 'quatre-vingt'}
def lettres(n):
    """Nombre -> mots français (pour comparer « 42 » entendu et « quarante-deux » écrit)."""
    if n < 17: return U[n]
    if n < 20: return 'dix-' + U[n - 10]
    if n < 100:
        d, u = divmod(n, 10)
        if d in (7, 9): return DIZ[d - 1] + ('-et-' if n == 71 else '-') + lettres(10 + u)
        return DIZ[d] + ('' if u == 0 else '-et-un' if u == 1 and d != 8 else '-' + U[u])
    if n < 1000:
        c, r = divmod(n, 100); return ('cent' if c == 1 else U[c] + '-cent') + ('' if r == 0 else '-' + lettres(r))
    if n < 1000000:
        m, r = divmod(n, 1000); return ('mille' if m == 1 else lettres(m) + '-mille') + ('' if r == 0 else '-' + lettres(r))
    return str(n)
def jetons(texte):
    """Texte -> liste de mots normalisés (apostrophes et traits d'union séparés, chiffres en lettres)."""
    texte = re.sub(r"\s+(['’-])", r"\1", texte.replace('«', ' ').replace('»', ' '))
    texte = re.sub(r"\d+", lambda m: lettres(int(m.group())) if len(m.group()) < 7 else m.group(), texte.replace('\u202f', ''))
    return [norm(w) for w in re.split(r"[\s'’\-]+", texte) if norm(w)]

dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', V], capture_output=True, text=True).stdout)
dire(f'=== DURÉE : {dur:.1f} s (prévu {C["duree"]:.1f} s)')
if TERA and dur < 70: alerte('moins de 70 s (minimum actu TERA 24 / C1 NEWS)')
if abs(dur - C['duree']) > 0.5: alerte('durée différente de la chronologie')

# ---------------------------------------------------------------- volume
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', V, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
dire(f'=== VOLUME : {I:.1f} LUFS (cible -14), crête vraie {TP:.1f} dBFS (max -1)')
if not -16 <= I <= -12: alerte('volume global hors cible')
if TP > -0.5: alerte('crête trop haute (risque de saturation)')
au = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', V, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def rms_db(a, b):
    x = au[int(a * 16000):int(b * 16000)]
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) if len(x) else -99
dire('=== NIVEAU PAR PARTIE (dB RMS) — voix et scènes doivent être proches (écart < 6 dB)')
niv_v = [rms_db(ph['debut'], ph['fin']) for ph in C['phrases']]
niv_s = [(p, rms_db(p['a'], p['b'])) for p in C['plans'] if p['scene']]
if niv_v: dire(f'  voix off : moyenne {np.mean(niv_v):.1f} dB (min {min(niv_v):.1f}, max {max(niv_v):.1f})')
for p, n in niv_s:
    dire(f'  scène {p["a"]:.1f}-{p["b"]:.1f} s : {n:.1f} dB')
    if niv_v and abs(n - np.mean(niv_v)) > 6: alerte(f'scène {p["a"]:.1f}s trop {"forte" if n > np.mean(niv_v) else "faible"} par rapport à la voix')

# ---------------------------------------------------------------- image : noir / figé
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', V, '-vf', 'blackdetect=d=0.3:pix_th=0.08,freezedetect=n=0.002:d=1.5', '-an', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
noirs = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r); figes = re.findall(r'freeze_start: ([\d.]+)', r)
dire(f'=== IMAGE : {len(noirs)} écran(s) noir(s), {len(figes)} image(s) figée(s) > 1,5 s')
for a, b in noirs:
    if float(a) < dur - 1.0: alerte(f'écran noir {a}-{b} s')
for a in figes: alerte(f'image figée à {float(a):.1f} s (extrait trop court ou fichier abîmé ?)')

# ---------------------------------------------------------------- planches 1 image / seconde
fo = ImageFont.truetype(os.path.dirname(os.path.abspath(__file__)) + '/assets/polices/Montserrat-900.ttf', 26)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', 'fps=1,scale=216:384', Q + 'f_%03d.jpg'], check=True)
fs = sorted(x for x in os.listdir(Q) if x.startswith('f_'))
for k in range(0, len(fs), 20):
    pl = Image.new('RGB', (216 * 10, 384 * 2))
    for j, x in enumerate(fs[k:k + 20]):
        im = Image.open(Q + x); ImageDraw.Draw(im).text((6, 4), f'{k + j}s', fill=(255, 255, 0), font=fo, stroke_width=3, stroke_fill=(0, 0, 0))
        pl.paste(im, ((j % 10) * 216, (j // 10) * 384))
    pl.save(f'{Q}planche_{k // 20:02d}.jpg', quality=82)
for x in fs: os.remove(Q + x)

# ---------------------------------------------------------------- texte entendu
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8')
segs, _ = m.transcribe(au, language='fr', word_timestamps=True, beam_size=5)
mots = []
for s in segs: mots += [(w.word.strip(), w.start, w.end, w.probability) for w in s.words]
def dans_voix(t): return any(ph['debut'] - 0.4 <= t <= ph['fin'] + 0.4 for ph in C['phrases'])
hyp = [w for w in mots if dans_voix(w[1])]
ref = jetons(' '.join(ph['texte'] for ph in C['phrases']))
# mots entendus -> jetons, en gardant l'instant de chaque jeton
hj = []
for w in hyp:
    for x in jetons(w[0]): hj.append((x, w[1]))
sm = difflib.SequenceMatcher(None, ref, [x for x, _ in hj], autojunk=False)
dire(f'=== TEXTE : {sm.ratio() * 100:.0f} % identique au script (viser ≥ 95 % ; les noms propres étrangers peuvent être mal écrits par Whisper)')
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != 'equal':
        dire(f'  {tag:8s} prévu « {" ".join(ref[i1:i2])} » -> entendu « {" ".join(x for x, _ in hj[j1:j2])} » @ {hj[j1][1] if j1 < len(hj) else -1:.1f}s')
if sm.ratio() < 0.9: alerte('trop d\'écarts entre le texte prévu et ce qu\'on entend')
dire('=== MOTS DOUTEUX (prob < 0,5) dans la voix off')
for w, a, b, p in hyp:
    if p < 0.5: dire(f'  {a:6.1f}s « {w} » ({p:.2f})')
if hyp:
    parole = sum(ph['fin'] - ph['debut'] for ph in C['phrases'])
    debit = len(hyp) / parole * 60
    dire(f'=== DÉBIT : {debit:.0f} mots/min (cible 170-195)')
    if not 160 <= debit <= 205: alerte('débit de parole anormal')
dire('=== SILENCES > 1,2 s pendant la voix off')
for (w1, a1, b1, _), (w2, a2, b2, _) in zip(hyp, hyp[1:]):
    if a2 - b1 > 1.2 and not any(p['scene'] and b1 - 0.5 <= p['a'] <= a2 for p in C['plans']): alerte(f'silence {b1:.1f}->{a2:.1f} s après « {w1} »')
for p in C['plans']:
    if p['scene']:
        sg, _ = m.transcribe(au[int(p['a'] * 16000):int(p['b'] * 16000)], language='fr', beam_size=5)   # la scène seule (sinon Whisper la saute)
        dd = ' '.join(s.text.strip() for s in sg)
        dire(f'  scène {p["a"]:.1f}-{p["b"]:.1f} s, dialogues entendus : « {dd[:600]} »')
        dire('  -> vérifie que la réplique importante est ENTIÈRE et que la scène ne coupe pas au milieu d\'une phrase')

# ---------------------------------------------------------------- image <-> voix
dire('=== CE QU\'ON VOIT PENDANT CHAQUE PHRASE (à comparer avec les planches)')
for ph in C['phrases']:
    vus = [p['v']['src'] + (f' [{p["v"].get("debut")}-{p["v"].get("fin")}]' if 'debut' in p['v'] else '') for p in C['plans'] if p['a'] < ph['fin'] and p['b'] > ph['debut']]
    dire(f'  {ph["debut"]:6.1f}s « {ph["texte"][:90]} »\n          -> {" | ".join(vus)}')
dire()
dire('=== VERDICT : ' + ('OK, aucune alerte automatique' if not ALERTES else f'{len(ALERTES)} ALERTE(S) : ' + ' ; '.join(ALERTES)))
dire('Regarde maintenant les planches qa/planche_*.jpg avec l\'outil Read (cadrage, textes coupés, logos de médias restants, SOURCE/mentions, image qui correspond à la phrase).')
open(Q + 'rapport.txt', 'w').write('\n'.join(L))

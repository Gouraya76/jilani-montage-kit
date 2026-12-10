"""Trouver et télécharger des extraits vidéo réels (Dailymotion : chaînes officielles).

    python3 sources.py recent [12]                      -> TERA 24 : actus les plus RÉCENTES d'abord, par tranche d'âge (≤ 12 h, puis 13 h, 14 h… jusqu'à 48 h),
                                                           ⚠ = fait divers choc probable (meurtre, drame, agression…)
    python3 sources.py actu [HEURES=30]                 -> vidéos des chaînes d'info des dernières heures, les plus vues d'abord
    python3 sources.py chercher "mots clés" [HEURES]    -> recherche d'info sur un sujet précis (toutes chaînes d'info connues)
    python3 sources.py films [page] [visited|recent]    -> extraits officiels de films/séries (AlloCiné « EXTRAIT »), les plus vus ou les plus récents
    python3 sources.py film "titre du film"             -> extraits + bande-annonce d'un film précis
    python3 sources.py tendances [HEURES=48] [@compte]  -> TERA 24 : sujets qui cartonnent sur le TikTok de Brut (vues, j'aime, commentaires, partages)
                                                           classés par vues par heure : idées de sujets (refaire l'actu, pas reposter leur vidéo)
    python3 sources.py telecharger ID_OU_ADRESSE DOSSIER -> DOSSIER/ID.mp4 + DOSSIER/ID_planche.jpg (1 image / s, numérotée)
    python3 sources.py transcrire FICHIER [debut fin]   -> dialogues minutés d'un extrait (Whisper) ; passage ≤ 20 s : mot par mot (pour couper juste)

YouTube est souvent bloqué depuis ces machines : utiliser Dailymotion en priorité.
"""
import html, json, os, subprocess, sys, time, urllib.parse, urllib.request, datetime
from PIL import Image, ImageDraw, ImageFont

INFO = {'x7z7sh': 'BFMTV', 'x24vth': 'CNEWS', 'xf4wt7': 'EUROPE 1', 'x32f7b': 'LE PARISIEN', 'x8kxf9': 'RTL',
        'x4y1gf8': 'EURONEWS', 'xa9gza': 'PUBLIC SÉNAT', 'x1uw2nk': 'BRUT'}
ALLOCINE = 'x5rjhv'
CHAMPS = 'id,title,owner.id,owner.username,created_time,duration,views_total,description'


def api(params):
    url = 'https://api.dailymotion.com/videos?' + urllib.parse.urlencode({**params, 'fields': CHAMPS})
    for e in range(4):
        try: return json.loads(urllib.request.urlopen(url, timeout=30).read())['list']
        except Exception as ex: print('nouvel essai', ex, file=sys.stderr); time.sleep(3 * (e + 1))
    return []


try:
    from zoneinfo import ZoneInfo; PARIS = ZoneInfo('Europe/Paris')
except Exception: PARIS = None
import re
CHOC = re.compile(r"\b(tu[ée]e?s?|morte?s?|meurt|meurtr\w*|assassin\w*|drames?|tragi\w*|agress\w*|poignard\w*|couteau\w*|arme blanche|fusillade|tirs?|"
                  r"incendi\w*|accident\w*|collision|disparu\w*|disparition|viol\w*|enl[eè]v\w*|kidnapp\w*|f[ée]minicide|infanticide|lynch\w*|"
                  r"rixe|tabass\w*|battue?|d[ée]c[èe]s|d[ée]c[ée]d\w*|victimes?|cadavre|corps sans vie|explosion|attentat|otages?|noy[ée]\w*|"
                  r"massacre|tuerie|abattue?|égorg\w*|bless[ée]s? grave\w*|mis en examen|garde à vue|interpell\w*)\b", re.I)


def choc(v):
    return bool(CHOC.search(html.unescape(v['title']) + ' ' + (v.get('description') or '')[:300]))


def afficher(vs):
    for v in vs:
        d = datetime.datetime.fromtimestamp(v['created_time'], PARIS).strftime('%d/%m %Hh%M')
        age = (time.time() - v['created_time']) / 3600
        print(f"{'⚠' if choc(v) else ' '} {v['id']:10s} {d} (il y a {age:4.1f} h) {v['duration']:4d}s {v['views_total']:>8d} vues  {INFO.get(v['owner.id'], v['owner.username'])[:12]:12s} {html.unescape(v['title'])[:110]}")


def telecharger(ident, dossier):
    os.makedirs(dossier, exist_ok=True)
    url = ident if ident.startswith('http') else f'https://www.dailymotion.com/video/{ident}'
    nom = ident if not ident.startswith('http') else 'clip%d' % int(time.time())
    sortie = f'{dossier.rstrip("/")}/{nom}.mp4'
    r = subprocess.run(['yt-dlp', '-q', '--no-playlist', '-f', 'bv*[height<=1080]+ba/b', '--merge-output-format', 'mp4',
                        '-o', sortie, url], capture_output=True, text=True)
    if not os.path.exists(sortie): sys.exit('TÉLÉCHARGEMENT IMPOSSIBLE : ' + r.stderr[-500:])
    info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', sortie],
                          capture_output=True, text=True).stdout
    j = json.loads(info); w, h = j['streams'][0]['width'], j['streams'][0]['height']; dur = float(j['format']['duration'])
    tmp = sortie[:-4] + '_f'; os.makedirs(tmp, exist_ok=True)
    tw = 240; th = int(tw * h / w)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sortie, '-vf', f'fps=1,scale={tw}:{th}', tmp + '/%04d.jpg'], check=True)
    fs = sorted(os.listdir(tmp))
    fo = ImageFont.truetype(os.path.dirname(os.path.abspath(__file__)) + '/assets/polices/Montserrat-900.ttf', 22)
    par = 8; lignes = (len(fs) + par - 1) // par
    for k in range(0, lignes, 12):        # une planche = 12 lignes de 8 images (96 s)
        pl = Image.new('RGB', (tw * par, th * min(12, lignes - k)))
        for j, x in enumerate(fs[k * par:(k + 12) * par]):
            im = Image.open(f'{tmp}/{x}'); ImageDraw.Draw(im).text((4, 2), f'{k * par + j}s', fill=(255, 255, 0), font=fo, stroke_width=3, stroke_fill=(0, 0, 0))
            pl.paste(im, ((j % par) * tw, (j // par) * th))
        pl.save(f'{sortie[:-4]}_planche{k // 12}.jpg', quality=80)
    for x in fs: os.remove(f'{tmp}/{x}')
    os.rmdir(tmp)
    print(f'OK {sortie}  {w}x{h}  {dur:.1f}s  planches : {sortie[:-4]}_planche*.jpg (repère : chiffre jaune = seconde)')


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'recent':
        # l'actu la plus récente d'abord : on regarde ≤ 12 h, puis on élargit heure par heure (13 h, 14 h, … 48 h)
        base = float(sys.argv[2]) if len(sys.argv) > 2 else 12
        vs = []
        for p in range(1, 11):
            l = api({'owners': ','.join(INFO), 'created_after': int(time.time() - 48 * 3600), 'sort': 'recent', 'limit': 100, 'page': p})
            vs += l
            if len(l) < 100: break
        vus, tous = set(), []
        for v in vs:
            if v['id'] in vus or not (25 <= v['duration'] <= 900) or 'météo' in v['title'].lower(): continue
            vus.add(v['id']); tous.append(v)
        print("Heure de Paris. ⚠ = fait divers choc probable. Prends le sujet CHOC le plus récent qui a au moins 2 vidéos utilisables.")
        bornes = [base] + [h for h in range(int(base) + 1, 49)]
        bas = 0
        for h in bornes:
            tr = [v for v in tous if bas * 3600 <= time.time() - v['created_time'] < h * 3600]
            if tr:
                print(f'\n===== {"moins de %d h" % h if bas == 0 else "entre %d h et %d h" % (bas, h)} : {len(tr)} vidéos, {sum(map(choc, tr))} ⚠')
                tr = sorted(tr, key=lambda v: (not choc(v), -v['views_total'])); afficher(tr[:45])
                if len(tr) > 45: print(f'   … et {len(tr) - 45} autres (moins vues ou pas ⚠)')
            bas = h
    elif a == 'actu':
        hrs = float(sys.argv[2]) if len(sys.argv) > 2 else 30
        vs = api({'owners': ','.join(INFO), 'created_after': int(time.time() - hrs * 3600), 'sort': 'visited', 'limit': 100})
        afficher([v for v in vs if 25 <= v['duration'] <= 900 and 'météo' not in v['title'].lower()])
    elif a == 'chercher':
        hrs = float(sys.argv[3]) if len(sys.argv) > 3 else 96
        vs = api({'search': sys.argv[2], 'created_after': int(time.time() - hrs * 3600), 'sort': 'relevance', 'limit': 50})
        afficher(vs)
    elif a == 'films':
        page = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        tri = sys.argv[3] if len(sys.argv) > 3 else 'visited'      # visited (les plus vus) ou recent (les plus récents)
        vs = api({'owners': ALLOCINE, 'search': 'extrait', 'sort': tri, 'limit': 100, 'page': page})
        afficher([v for v in vs if 'extrait' in v['title'].lower() and 20 <= v['duration'] <= 400])
    elif a == 'film':
        vs = api({'owners': ALLOCINE, 'search': sys.argv[2], 'sort': 'relevance', 'limit': 40})
        afficher(vs)
    elif a == 'tendances':           # python3 sources.py tendances [HEURES] [@compte] -> ce qui fait des vues sur TikTok (Brut par défaut)
        hrs = float(sys.argv[2]) if len(sys.argv) > 2 else 48
        cpt = sys.argv[3].lstrip('@') if len(sys.argv) > 3 else 'brutofficiel'
        out = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', '80', f'https://www.tiktok.com/@{cpt}'],
                             capture_output=True, text=True, timeout=300).stdout
        maint = time.time(); lst = []
        for v in (json.loads(out).get('entries', []) if out.strip() else []):
            ts = v.get('timestamp') or 0; age = (maint - ts) / 3600
            if not ts or age > hrs: continue
            vu = v.get('view_count') or 0
            lst.append((vu / max(age, 1), vu, v.get('like_count') or 0, v.get('comment_count') or 0, v.get('repost_count') or 0, age, v.get('duration'),
                        (v.get('description') or v.get('title') or '').replace('\n', ' ')[:160], v.get('id')))
        if not lst: print('rien trouvé (TikTok a peut-être bloqué la lecture : réessayer, ou faire une recherche web « Brut » + sujet)')
        for r in sorted(lst, reverse=True)[:25]:
            print(f"{r[1]/1e3:>7.0f} k vues ({r[0]/1e3:.0f} k/h) · {r[2]/1e3:.0f} k j'aime · {r[3]} com · {r[4]} partages · il y a {r[5]:.0f} h · {r[6]} s\n    {r[7]}\n    https://www.tiktok.com/@{cpt}/video/{r[8]}")
    elif a == 'telecharger': telecharger(sys.argv[2], sys.argv[3])
    elif a == 'transcrire':          # python3 sources.py transcrire FICHIER [debut fin] -> dialogues minutés (pour comprendre une scène)
        from faster_whisper import WhisperModel
        f = sys.argv[2]; d0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; d1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
        import numpy as np
        au = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(d0), '-t', str(d1 - d0), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                          capture_output=True).stdout, np.float32)
        mots = d1 - d0 <= 20      # court passage : un mot par ligne avec son instant exact (pour couper une scène au bon endroit)
        segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(au, language='fr', beam_size=5, word_timestamps=mots)
        for s in segs:
            if mots:
                for w in s.words: print(f'{d0 + w.start:7.2f} -> {d0 + w.end:7.2f}  {w.word.strip()}')
            else: print(f'{d0 + s.start:7.1f} -> {d0 + s.end:7.1f}  {s.text.strip()}')

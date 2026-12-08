"""Trouver et télécharger des extraits vidéo réels (Dailymotion : chaînes officielles).

    python3 sources.py actu [HEURES=30]                 -> vidéos des chaînes d'info des dernières heures, les plus vues d'abord
    python3 sources.py chercher "mots clés" [HEURES]    -> recherche d'info sur un sujet précis (toutes chaînes d'info connues)
    python3 sources.py films [page] [visited|recent]    -> extraits officiels de films/séries (AlloCiné « EXTRAIT »), les plus vus ou les plus récents
    python3 sources.py film "titre du film"             -> extraits + bande-annonce d'un film précis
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


def afficher(vs):
    for v in vs:
        d = datetime.datetime.fromtimestamp(v['created_time']).strftime('%d/%m %Hh%M')
        print(f"{v['id']:10s} {d} {v['duration']:4d}s {v['views_total']:>8d} vues  {INFO.get(v['owner.id'], v['owner.username'])[:12]:12s} {html.unescape(v['title'])[:110]}")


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
    if a == 'actu':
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

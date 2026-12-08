"""Hébergement public (Cloudflare R2) des vidéos pour Metricool + historique des sujets déjà traités.

    python3 publier.py envoyer FICHIER CLE        -> affiche l'adresse publique (https://pub-....r2.dev/CLE), vérifiée
    python3 publier.py historique COMPTE          -> liste des sujets déjà publiés (pour ne jamais refaire le même)
    python3 publier.py ajouter COMPTE "sujet" "id_source" "adresse_video"

L'authentification Cloudflare est ajoutée automatiquement par le proxy de la session (aucune clé ici).
"""
import json, subprocess, sys, time, datetime

COMPTE_CF = '4deba77176b4a1bd60c9e142914f8647'
SEAU = 'tera24-videos'
API = f'https://api.cloudflare.com/client/v4/accounts/{COMPTE_CF}/r2/buckets/{SEAU}/objects/'
PUBLIC = 'https://pub-c875033485694b94b4d554735dfd0332.r2.dev/'


def curl(*args):
    return subprocess.run(['curl', '-s', '--max-time', '600', '--retry', '3', *args], capture_output=True)


def envoyer(fichier, cle, type_='video/mp4'):
    for essai in range(4):
        r = curl('-X', 'PUT', '-H', f'Content-Type: {type_}', '--data-binary', '@' + fichier, API + cle)
        try: ok = json.loads(r.stdout).get('success')
        except Exception: ok = False
        if ok: break
        print('nouvel essai', r.stdout[:300], flush=True); time.sleep(5 * (essai + 1))
    else: sys.exit('ENVOI IMPOSSIBLE vers Cloudflare R2')
    code = curl('-o', '/dev/null', '-w', '%{http_code}', '-I', PUBLIC + cle).stdout.decode()
    if code != '200': sys.exit(f'ADRESSE PUBLIQUE INJOIGNABLE ({code})')
    return PUBLIC + cle


def lire_historique(compte):
    r = curl(PUBLIC + f'historique_{compte}.json?x={int(time.time())}')
    try: return json.loads(r.stdout)
    except Exception: return []


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'envoyer': print(envoyer(sys.argv[2], sys.argv[3]))
    elif a == 'historique':
        for h in lire_historique(sys.argv[2])[-60:]: print(h['date'], '|', h['id_source'], '|', h['sujet'])
    elif a == 'ajouter':
        c = sys.argv[2]; h = lire_historique(c)
        h.append({'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'sujet': sys.argv[3], 'id_source': sys.argv[4], 'video': sys.argv[5]})
        open('/tmp/hist.json', 'w').write(json.dumps(h[-400:], ensure_ascii=False, indent=0))
        envoyer('/tmp/hist.json', f'historique_{c}.json', 'application/json'); print('HISTORIQUE OK', len(h))

"""Voix off Fish Audio, phrase par phrase, à partir du projet.json.

    python3 voix.py verifier                 -> « CLÉ OK » si la clé Fish Audio (secret réseau) marche
    python3 voix.py DOSSIER_PROJET           -> DOSSIER/voix/sNN.mp3 (Fish) puis fitNN.wav (silences coupés) + durees.json
    python3 voix.py DOSSIER_PROJET 3 7       -> refait seulement les phrases 3 et 7 (après une erreur entendue au contrôle)
    python3 voix.py ecouter DOSSIER [3 7]    -> ce que Whisper comprend de chaque phrase (contrôle rapide AVANT le montage)

Les phrases sont numérotées dans l'ordre où elles apparaissent dans les blocs "voix" du projet.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.request

VOIX_DEFAUT = '966a09df9c194c04818dbb9bf27e6ae0'   # voix « frances 1 » choisie par le propriétaire
VOIX_COMPTE = {'c1news': 'f4dd1fa4d97b41068a795a2619ecd437'}   # C1 NEWS : voix envoyée par Jilani le 13/12/2026


def tts(texte, voix, sortie):
    corps = {'text': texte, 'format': 'mp3', 'mp3_bitrate': 192, 'normalize': True, 'latency': 'normal', 'reference_id': voix}
    for essai in range(5):
        try:
            req = urllib.request.Request('https://api.fish.audio/v1/tts', data=json.dumps(corps).encode(), method='POST',
                                         headers={'Content-Type': 'application/json', 'model': 's2.1-pro-free'})
            data = urllib.request.urlopen(req, timeout=180).read()
            if len(data) < 2000: raise RuntimeError('réponse trop courte')
            open(sortie, 'wb').write(data); return
        except urllib.error.HTTPError as e:
            if e.code in (401, 402, 403): sys.exit(f'FISH AUDIO REFUSE ({e.code}) : clé absente ou crédit épuisé')
            print('nouvel essai', e, flush=True)
        except Exception as e:
            print('nouvel essai', e, flush=True)
        time.sleep(4 * (essai + 1))
    sys.exit('FISH AUDIO : échec après 5 essais')


def duree(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def phrases(projet):
    out = []
    for b in projet['blocs']:
        if b['type'] == 'voix': out += b['phrases']
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'ecouter':      # python3 voix.py ecouter DOSSIER [N ...] : ce que Whisper entend dans chaque phrase
        from faster_whisper import WhisperModel
        D = sys.argv[2].rstrip('/') + '/'; S = phrases(json.load(open(D + 'projet.json')))
        m = WhisperModel('small', device='cpu', compute_type='int8')
        for i in ([int(x) for x in sys.argv[3:]] or range(len(S))):
            import numpy as np
            au = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f'{D}voix/fit{i:02d}.wav', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                              capture_output=True).stdout, np.float32)
            segs, _ = m.transcribe(au, language='fr', beam_size=5, word_timestamps=True)
            ws = [w for s in segs for w in s.words]
            doute = [f'{w.word.strip()}({w.probability:.2f})' for w in ws if w.probability < 0.5]
            print(f'{i:02d} prévu   : {S[i]}\n   entendu : {"".join(w.word for w in ws).strip()}' + (f'\n   douteux : {" ".join(doute)}' if doute else ''))
        sys.exit()
    if sys.argv[1] == 'verifier':
        d = '/tmp/verif_fish.mp3'
        tts('Test.', VOIX_DEFAUT, d); print('CLÉ OK'); sys.exit()
    D = sys.argv[1].rstrip('/') + '/'
    P = json.load(open(D + 'projet.json'))
    voix, tempo = P.get('voix_id', VOIX_COMPTE.get(P.get('compte'), VOIX_DEFAUT)), P.get('tempo', 1.0)
    os.makedirs(D + 'voix', exist_ok=True)
    S = phrases(P)
    refaire = {int(x) for x in sys.argv[2:]}
    durees = []
    for i, t in enumerate(S):
        mp3, wav = f'{D}voix/s{i:02d}.mp3', f'{D}voix/fit{i:02d}.wav'
        txt_old = f'{D}voix/s{i:02d}.txt'
        deja = os.path.exists(mp3) and os.path.exists(txt_old) and open(txt_old).read() == t
        if i in refaire or not deja:
            tts(t, voix, mp3); open(txt_old, 'w').write(t); print(f'{i:02d} voix ok', flush=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                        f'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=stop_periods=-1:stop_duration=0.06:stop_threshold=-40dB:stop_silence=0.03,atempo={tempo}',
                        '-ar', '44100', '-ac', '1', wav], check=True)
        durees.append(round(duree(wav), 3))
    json.dump(durees, open(D + 'voix/durees.json', 'w'))
    mots = sum(len(s.split()) for s in S)
    print(f'VOIX OK : {len(S)} phrases, {sum(durees):.1f} s de parole, {mots / sum(durees) * 60:.0f} mots/min')

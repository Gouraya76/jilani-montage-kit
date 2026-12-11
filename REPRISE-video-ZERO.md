# Reprise : vidéo de présentation « ZERO »

À lire par le Claude qui reprend ce travail. Parle à Jilani en français simple et court.

## Objectif de Jilani
Une vidéo de 45 s à 1 min qui explique tout ce que fait **ZERO, l'assistant IA ultime**. En la voyant, on doit se dire : « Ah ouais, j'ai tout compris, c'est une dinguerie ».
- Contenu de départ : une infographie ZERO avec un prompt pour Gemini (vidéo cinématique, sphère neuronale qui pulse, démo CapCut, voix off féminine française élégante).
- Style à copier : une courte vidéo Gemini (fond spatial violet et bleu, sphère neuronale néon, panneaux en verre).

## Ce qui est fait ✅
- La vidéo est **terminée et livrée** : 1 min 06, en 16:9, en 4K (3840×2160, 30 i/s) et en 1080p.
- La voix off est féminine et française : voix Fish Audio « Voix Narratrice Claire », id `0638c82cfa894e8fb71f42487f69e050`, modèle gratuit `s2.1-pro-free`.
- La musique électro et les bruitages sont générés par le script. Les sous-titres sont incrustés.
- Les scènes, dans l'ordre : accroche, apparition de ZERO, 01 Intelligence, 02 Voix, 03 Remote Control, 04 Création, Exemple CapCut (12 projets envoyés à la corbeille, puis « Mission terminée »), 05 Multi-IA, 06 Gestion et automatisation, 07 PC/Android/Cloud 24/7, 08 Sécurité et J-Research Lab, puis le récapitulatif final « Tu parles. Il exécute. »

## Où sont les fichiers
- Code de la vidéo : `videos/zero-presentation/`
  - `index.html`, `engine.js` (fond, sphère, faisceaux, effets) et `scenes.js` (toutes les scènes, le minutage et les sous-titres).
  - `voix/segs.json` contient le texte de la voix off, phrase par phrase. `voix/voice.wav` est la voix off déjà assemblée. `voix/cues.json` et `voix/words.json` donnent le minutage.
  - `audio.py` crée la musique et les bruitages, puis fait le mixage final.
- **Les vidéos finales (MP4) ne sont pas sur GitHub.** La 4K pèse 142 Mo, au-dessus de la limite de GitHub. Elles ont été envoyées à Jilani dans la conversation Claude Code. Si elles sont perdues, il faut refaire le rendu (voir plus bas).

## Refaire ou modifier la vidéo
Il faut : Chromium avec Playwright (`require('playwright')`), ffmpeg et Python 3 avec numpy.
```bash
cd videos/zero-presentation
node snap.js 4.6 33.6 64     # aperçus dans snaps/ (fais d'abord : mkdir -p snaps)
node render.js video4k.mp4 2 30          # 4K ; mettre 1 au lieu de 2 pour du 1080p
python3 audio.py "$PWD" "$PWD/voix/voice.wav"   # crée mix.wav (lit sfx.json, produit par render.js)
ffmpeg -i video4k.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ZERO_presentation_4K.mp4
```
Pour aller plus vite, on peut lancer `render.js` en 3 morceaux en parallèle (`... 2 30 0 22.2`, `22.2 44.4`, `44.4 66.51`), puis les recoller avec `ffmpeg -f concat`.

Pour changer le texte de la voix off : modifie `voix/segs.json` et refais les fichiers audio avec l'API Fish Audio (`POST https://api.fish.audio/v1/tts`, en-tête `model: s2.1-pro-free`). Ensuite, recalcule `cues.json` et `words.json` (faster-whisper) et adapte les temps dans `scenes.js`.

## Prochaines étapes possibles (à proposer à Jilani)
- Une version verticale 9:16 pour TikTok.
- Une autre voix off, ou un autre texte.

## En attente de Jilani
Rien pour l'instant.

## Règles à respecter
- Parler en français, simple et très court : Jilani n'est pas technicien.
- **Aucun secret sur GitHub.** La clé Fish Audio est un « secret réseau » de l'environnement Claude Code (Jilani la colle lui-même dans : menu de l'environnement → Modifier → Secrets réseau). Elle n'est jamais dans le code.
- Ne pas recréer de jeu ou de marque existante. Les logos des intégrations (ChatGPT, Claude, Gemini, TikTok…) servent seulement d'illustration.
- Le CLAUDE.md du dépôt dit de ne rien pousser sur GitHub. Cet enregistrement est une exception faite pour la reprise.
- Aucune tâche programmée et aucun agent n'est en place pour ce travail.

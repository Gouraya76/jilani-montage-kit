# Reprise de la session « Vidéo tera24 » (compte Claude « vidéos »)

Mis à jour le 11/12/2026. Pour un autre Claude, sur un autre compte : tout est ici, pas besoin de demander à Jilani.

## Qui et comment parler
- Jilani (GitHub Gouraya76), pas technicien : **français simple, phrases courtes**.
- Mémoire complète : dépôt privé **`Gouraya76/cerveau`** → lire `INDEX.md`, puis `niches/actualite-tera24.md` (section 0 = règles en vigueur), `boite-a-outils/Skills et plugins installés.md`, `registres/decisions.md` (DEC-011, DEC-012).

## Objectif
Compte TikTok d'actualité **TERA 24** (`tera24_24`) : **5 vidéos par jour**, faites et publiées automatiquement.

## Ce qui est en place
- **Tâche programmée** `trig_01VwVCJvQtEnGWMRgu4TThQM` (compte « vidéos ») : `CRON_TZ=Europe/Paris 17 8,11,14,17,20 * * *`, connecteur Metricool. Chaque lancement fait 1 vidéo et la programme sur Metricool. Les lancements de 11 h et 17 h prennent un sujet « qui cartonne » sur le TikTok de Brut (`sources.py tendances`).
- **Moteur** : ce dépôt, branche **`ccr-55388fb6-bat7k7`**, dossier `tera24/` (méthode complète : `tera24/CONSIGNES.md`). Copie : `Gouraya76/actualite`, dossier `moteur-tera24/`.
- **Skills et plugins** : `Gouraya76/skills-et-agents` (218 skills, 39 agents, kit jeux vidéo). Mode d'emploi : `PLUGINS-A-INSTALLER.md` et la fiche du cerveau.

## Règles de Jilani (TERA 24)
- Actu choc la plus récente (≤ 12 h, sinon heure par heure) ; thèmes : faits divers choquants, ravages de la drogue dans le monde ; 1 à 2 vidéos par jour sur des sujets qui cartonnent chez Brut (refaire l'actu, jamais reposter).
- Ancienne affaire possible, mais vraie date dite dans la voix ; la date en haut à gauche = jour de fabrication.
- Vrais extraits seulement, pas d'image IA, pas de musique, pas de bruitage. Logos des médias effacés, « SOURCE : MÉDIA » en bas.
- Voix Fish Audio « frances 1 ». Début « Un terrible drame à … ». Minimum 70 s. Faits vérifiés, conditionnel, présomption d'innocence. Fin : question + « Donnez votre avis en commentaire, et abonnez-vous à TERA 24. »
- Contrôle qualité poussé (`qa.py` + toutes les planches) avant toute publication.
- Publication **uniquement via Metricool** (blogId 8676646). Jamais le mot de passe TikTok.
- Ne jamais pousser sur `main` de ce dépôt (les membres JILANI MONEY l'utilisent). Jamais `rm` avec un joker.

## Secrets (jamais dans GitHub)
Secrets réseau de l'environnement cloud : api.fish.audio (clé Fish Audio), api.cloudflare.com (R2). Connecteur Metricool dans claude.ai. Jilani les ajoute lui-même dans le nouveau compte.

## Construire / tester
`apt-get install ffmpeg fonts-noto-color-emoji` ; `pip install faster-whisper yt-dlp opencv-python-headless numpy pillow`.
Une vidéo : `tera24/CONSIGNES.md` (plan → aperçu → rendu → qa → publier.py envoyer → Metricool → publier.py ajouter).

## En attente de Jilani
- Reel Instagram DeR5e83kV1C : il doit envoyer les liens des skills (donnés en message privé).
- Session « TikTok Shop vidéos » : il doit lui écrire « Oui, envoie tout sur jilani-money, branche tiktok-shop ».

## À faire par le compte principal (Claude Max)
Chantier `cerveau/chantiers/securite-et-depots-prives.md` : passer XTerra et JARVIS-BY-JILANIqqqq en privé (pas jilani-montage-kit sans accord), audit de sécurité des sites et applis.

# POC — Implémentation de référence v0.1

Backend FastAPI qui implémente le pilier **contenu numérique** du protocole Alethea : empreintes perceptuelles (pHash), matching par fenêtre glissante, signature et vérification depuis un fichier ou une URL.

Le frontend est intégré directement au site Next.js sous la route `/try` (voir `src/app/[locale]/try/page.tsx`).

## Origine

Ce backend est dérivé du POC `signcheck` développé par l'équipe Annei (lab.annei.fr/signcheck). Il sert d'implémentation de référence v0.1 pour le pilier contenu numérique.

Ce que le POC **fait** :
- Calcul pHash image (un hash) et vidéo (un array de pHash extraits par ffmpeg, 1 frame/sec).
- Signature : enregistrement d'un record avec owner libre + liste de hashes dans un `registry.json`.
- Vérification : sliding-window matching, tolérant aux trims et recompressions.
- Vérification par URL : download direct ou via yt-dlp pour les contenus de réseaux sociaux.

Ce que le POC **ne fait pas encore** (à coder dans la v1) :
- Signature cryptographique ECDSA / Ed25519 (le record actuel n'est pas signé crypto).
- Vérification d'identité KYC (le champ `owner` est libre).
- Écriture on-chain (le registre est un fichier JSON local).

C'est intentionnel : le pilier contenu est le plus dur techniquement à valider. Les piliers identité et registre sont des problèmes résolus par ailleurs (eIDAS, smart contracts standards), il s'agit de les intégrer dans une v1.

## Stack

- Python 3.11+
- FastAPI + uvicorn
- imagehash (pHash)
- Pillow (image processing)
- ffmpeg + ffprobe (extraction frames vidéo, à installer system-wide)
- yt-dlp (download URL, à installer en `pip`)

## Démarrer en local

```bash
cd poc/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8766
```

Puis depuis `/home/kevin/aletheaprotocol` :

```bash
echo 'NEXT_PUBLIC_POC_API_URL=http://127.0.0.1:8766' >> .env.local
npm run dev
```

Et ouvrir <http://localhost:3000/fr/try>.

## Déploiement prod

Cf. `docs/DEPLOYMENT.md` du repo. Pattern : service systemd `aletheaprotocol-poc-api.service` sur port `127.0.0.1:8766`, nginx proxify `/api/poc/` du domaine vers ce port.

## Licence

AGPLv3 (identique au reste du repo). Toute modification distribuée publiquement doit être rendue ouverte.

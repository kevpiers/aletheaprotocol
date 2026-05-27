"""
Signcheck API — MVP signature et vérification d'images ET vidéos via perceptual hash.

Images : 1 pHash. Vidéos : array de pHash extraits par ffmpeg (1 frame / sec, 4-60 frames).
Verify : alignement sliding-window (gère trims vidéo, dégénère en simple distance pour image).

Storage : registry.json + uploads/<id>.<ext>. Pas de DB.
"""

import json
import math
import os
import subprocess
import tempfile
import uuid
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import imagehash
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PIL import Image
from pydantic import BaseModel

DATA_DIR = Path(os.environ.get("SIGNCHECK_DATA_DIR", Path(__file__).resolve().parent))
REGISTRY_FILE = DATA_DIR / "registry.json"
UPLOADS_DIR = DATA_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tiff"}
VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}
ALLOWED_EXT = IMAGE_EXT | VIDEO_EXT

# pour vidéos : 1 frame / sec, min 4, max 60 (trade-off densité vs perf ffmpeg)
VIDEO_FRAME_INTERVAL_SEC = 1.0
VIDEO_MIN_FRAMES = 4
VIDEO_MAX_FRAMES = 60

app = FastAPI(title="Signcheck API", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_registry() -> list[dict]:
    if not REGISTRY_FILE.exists():
        return []
    with REGISTRY_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise RuntimeError("registry.json doit contenir une liste")
    return data


def save_registry(registry: list[dict]) -> None:
    with REGISTRY_FILE.open("w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)


def get_video_duration(path: Path) -> float:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    try:
        return float(out.stdout.strip())
    except ValueError:
        raise HTTPException(status_code=400, detail="vidéo illisible (ffprobe ne renvoie pas de durée)")


def extract_video_phashes(path: Path) -> tuple[list[imagehash.ImageHash], float]:
    duration = get_video_duration(path)
    if duration <= 0:
        raise HTTPException(status_code=400, detail=f"durée vidéo invalide : {duration}")

    n_frames = max(VIDEO_MIN_FRAMES, min(VIDEO_MAX_FRAMES, math.ceil(duration / VIDEO_FRAME_INTERVAL_SEC)))
    timestamps = [duration * (i + 0.5) / n_frames for i in range(n_frames)]

    hashes: list[imagehash.ImageHash] = []
    with tempfile.TemporaryDirectory() as td:
        for i, ts in enumerate(timestamps):
            frame = Path(td) / f"f_{i:03d}.jpg"
            try:
                subprocess.run(
                    [
                        "ffmpeg", "-loglevel", "error",
                        "-ss", f"{ts:.3f}",
                        "-i", str(path),
                        "-frames:v", "1",
                        "-q:v", "2",
                        "-y", str(frame),
                    ],
                    check=True, capture_output=True,
                )
            except subprocess.CalledProcessError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"ffmpeg a échoué sur frame {i} (ts={ts:.2f}s): {e.stderr.decode(errors='ignore')[:200]}",
                )
            if not frame.exists():
                raise HTTPException(status_code=400, detail=f"frame {i} non générée par ffmpeg")
            with Image.open(frame) as img:
                hashes.append(imagehash.phash(img.convert("RGB")))
    return hashes, duration


def compute_phashes_from_bytes(
    raw: bytes, suffix: str
) -> tuple[str, list[imagehash.ImageHash], float | None]:
    """Core : à partir des bytes + extension, retourne (media_type, hashes, duration|None)."""
    if suffix not in ALLOWED_EXT:
        raise HTTPException(
            status_code=400,
            detail=f"Format non supporté : {suffix or 'inconnu'}. Accepté : {sorted(ALLOWED_EXT)}",
        )
    if not raw:
        raise HTTPException(status_code=400, detail="Fichier vide")

    if suffix in IMAGE_EXT:
        try:
            img = Image.open(BytesIO(raw)).convert("RGB")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Image illisible : {e}")
        return "image", [imagehash.phash(img)], None

    # vidéo : ffmpeg a besoin d'un fichier sur disque
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(raw)
        tmp_path = Path(tmp.name)
    try:
        hashes, duration = extract_video_phashes(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)
    return "video", hashes, duration


def compute_phashes_from_upload(
    upload: UploadFile,
) -> tuple[str, list[imagehash.ImageHash], bytes, str, float | None]:
    suffix = Path(upload.filename or "").suffix.lower()
    raw = upload.file.read()
    media_type, hashes, duration = compute_phashes_from_bytes(raw, suffix)
    return media_type, hashes, raw, suffix, duration


def _direct_download(url: str, suffix: str) -> tuple[bytes, str, str] | None:
    """Tente un download HTTP direct si l'URL pointe sur un fichier média connu.
    Retourne (raw, suffix, title) ou None si pas applicable."""
    import urllib.request
    if suffix not in ALLOWED_EXT:
        return None
    req = urllib.request.Request(
        url,
        headers={
            # UA descriptif pour passer les policies type Wikimedia
            "User-Agent": "signcheck/0.3.0 (+https://lab.annei.fr/signcheck) Annei Lab",
            "Accept": "image/*,video/*;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            # cap 50MB
            raw = resp.read(50 * 1024 * 1024 + 1)
            if len(raw) > 50 * 1024 * 1024:
                raise HTTPException(status_code=413, detail="fichier > 50MB")
        title = url.rsplit("/", 1)[-1].split("?")[0] or url
        return raw, suffix, title
    except HTTPException:
        raise
    except Exception:
        return None  # on tentera yt-dlp en fallback


def download_from_url(url: str) -> tuple[bytes, str, str]:
    """Download via direct HTTP (si extension média) puis yt-dlp en fallback.
    Retourne (raw_bytes, suffix, source_title)."""
    url = url.strip()
    if not url or not (url.startswith("http://") or url.startswith("https://")):
        raise HTTPException(status_code=400, detail="URL http(s) requise")

    # try direct si l'URL pointe sur un fichier image/vidéo
    url_path = url.split("?")[0].split("#")[0]
    url_suffix = Path(url_path).suffix.lower()
    direct = _direct_download(url, url_suffix)
    if direct:
        return direct

    with tempfile.TemporaryDirectory() as td:
        out_template = str(Path(td) / "media.%(ext)s")
        try:
            result = subprocess.run(
                [
                    "yt-dlp",
                    "--no-playlist",
                    "--no-warnings",
                    "--no-progress",
                    "--max-filesize", "50M",
                    "--socket-timeout", "30",
                    "--print", "after_move:filepath",
                    "--print", "title",
                    "-o", out_template,
                    url,
                ],
                capture_output=True, text=True, timeout=90,
            )
        except subprocess.TimeoutExpired:
            raise HTTPException(status_code=504, detail="timeout download (90s)")

        if result.returncode != 0:
            err = (result.stderr or "").strip().splitlines()
            last = err[-1] if err else "erreur yt-dlp inconnue"
            # cas fréquent : login requis (stories privées, contenu age-gated...)
            lower = last.lower()
            if "login" in lower or "private" in lower or "cookies" in lower or "authentication" in lower:
                raise HTTPException(status_code=401, detail=f"contenu non accessible publiquement : {last}")
            raise HTTPException(status_code=400, detail=f"yt-dlp : {last}")

        # parse stdout : filepath\n title\n
        lines = [l for l in result.stdout.splitlines() if l.strip()]
        filepath = None
        title = url
        for line in lines:
            p = Path(line)
            if p.exists() and p.is_file():
                filepath = p
            else:
                title = line
        if filepath is None:
            # fallback : scanne le tmpdir
            files = [p for p in Path(td).iterdir() if p.is_file()]
            if not files:
                raise HTTPException(status_code=400, detail="aucun fichier téléchargé")
            filepath = files[0]

        suffix = filepath.suffix.lower()
        raw = filepath.read_bytes()

    return raw, suffix, title


def record_hashes(record: dict) -> list[imagehash.ImageHash]:
    """Retourne la liste de pHash d'un record (compat ancien schema 'phash' single)."""
    if "phashes" in record:
        return [imagehash.hex_to_hash(h) for h in record["phashes"]]
    if "phash" in record:
        return [imagehash.hex_to_hash(record["phash"])]
    raise ValueError("record sans phash")


def sliding_min_avg_distance(short: list, longer: list) -> tuple[float, int]:
    """Cherche le meilleur alignement de la séquence courte dans la longue.
    Retourne (avg_distance_min, offset_dans_la_longue)."""
    if len(short) > len(longer):
        short, longer = longer, short
    n, m = len(short), len(longer)
    best_avg = None
    best_offset = 0
    for i in range(m - n + 1):
        total = sum(short[j] - longer[i + j] for j in range(n))
        avg = total / n
        if best_avg is None or avg < best_avg:
            best_avg = avg
            best_offset = i
    return float(best_avg), best_offset


@app.get("/health")
def health():
    return {"status": "ok", "registry_size": len(load_registry()), "version": "0.3.0"}


@app.post("/sign")
def sign(file: UploadFile = File(...), owner: str = Form(...)):
    owner = owner.strip()
    if not owner:
        raise HTTPException(status_code=400, detail="owner requis")

    media_type, hashes, raw, suffix, duration = compute_phashes_from_upload(file)

    record_id = str(uuid.uuid4())
    stored_path = UPLOADS_DIR / f"{record_id}{suffix}"
    stored_path.write_bytes(raw)

    record = {
        "id": record_id,
        "owner": owner,
        "media_type": media_type,
        "phashes": [str(h) for h in hashes],
        "n_frames": len(hashes),
        "duration_sec": duration,
        "original_filename": file.filename,
        "stored_file": stored_path.name,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    registry = load_registry()
    registry.append(record)
    save_registry(registry)

    return {"signed": True, "record": record}


def _verify_against_registry(
    submitted_hashes: list, submitted_media_type: str, submitted_duration: float | None,
    threshold: float, extra: dict | None = None,
) -> dict:
    registry = load_registry()
    if not registry:
        return {"match": False, "reason": "registry vide", "registry_size": 0}

    scored = []
    for record in registry:
        try:
            reg_hashes = record_hashes(record)
        except Exception:
            continue
        avg_dist, offset = sliding_min_avg_distance(submitted_hashes, reg_hashes)
        scored.append({
            "record": record,
            "avg_distance": round(avg_dist, 2),
            "offset_frames": offset,
            "submitted_frames": len(submitted_hashes),
            "registered_frames": len(reg_hashes),
        })

    if not scored:
        return {"match": False, "reason": "aucun pHash valide", "registry_size": len(registry)}

    scored.sort(key=lambda x: x["avg_distance"])
    best = scored[0]
    is_match = best["avg_distance"] <= threshold

    if best["record"].get("media_type") == "video" and best["record"].get("duration_sec"):
        d = best["record"]["duration_sec"]
        n = best["registered_frames"]
        best["offset_sec"] = round((best["offset_frames"] + 0.5) * d / n, 1)

    result = {
        "match": is_match,
        "threshold": threshold,
        "submitted_media_type": submitted_media_type,
        "submitted_frames": len(submitted_hashes),
        "submitted_duration_sec": submitted_duration,
        "best": best,
        "top": scored[:5],
        "registry_size": len(registry),
    }
    if extra:
        result.update(extra)
    return result


@app.post("/verify")
def verify(file: UploadFile = File(...), threshold: float = Form(8)):
    media_type, submitted_hashes, _, _, duration = compute_phashes_from_upload(file)
    return _verify_against_registry(submitted_hashes, media_type, duration, threshold)


class VerifyUrlBody(BaseModel):
    url: str
    threshold: float = 8


@app.post("/verify-url")
def verify_url(body: VerifyUrlBody):
    raw, suffix, title = download_from_url(body.url)
    media_type, submitted_hashes, duration = compute_phashes_from_bytes(raw, suffix)
    return _verify_against_registry(
        submitted_hashes, media_type, duration, body.threshold,
        extra={
            "source_url": body.url,
            "source_title": title,
            "downloaded_suffix": suffix,
            "downloaded_size_bytes": len(raw),
        },
    )


@app.get("/list")
def list_records():
    return {"records": load_registry()}


@app.delete("/record/{record_id}")
def delete_record(record_id: str):
    registry = load_registry()
    remaining = [r for r in registry if r["id"] != record_id]
    if len(remaining) == len(registry):
        raise HTTPException(status_code=404, detail="record introuvable")

    removed = next(r for r in registry if r["id"] == record_id)
    stored = UPLOADS_DIR / removed["stored_file"]
    if stored.exists():
        stored.unlink()

    save_registry(remaining)
    return {"deleted": True, "id": record_id}


@app.get("/media/{stored_file}")
def get_media(stored_file: str):
    path = UPLOADS_DIR / stored_file
    if not path.exists() or path.parent != UPLOADS_DIR:
        raise HTTPException(status_code=404, detail="média introuvable")
    return FileResponse(path)


# alias rétro-compat de l'ancienne route /image
@app.get("/image/{stored_file}")
def get_image_legacy(stored_file: str):
    return get_media(stored_file)

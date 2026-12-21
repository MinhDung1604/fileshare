import os
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    astro_dir: Path  # no default: refuse to start without it (env ASTRO_DIR)
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
ASTRO_DIR = settings.astro_dir

# Fail fast: never mkdir the destination. A wrong path must crash at startup,
# not silently save photos somewhere that disappears with the container.
if not ASTRO_DIR.is_dir():
    raise SystemExit(f"ASTRO_DIR={ASTRO_DIR} does not exist, refusing to start")

# Unfinished uploads live here. Same drive as ASTRO_DIR, so the final rename is instant.
INCOMING = ASTRO_DIR / ".incoming"
INCOMING.mkdir(exist_ok=True)

app = FastAPI()


def free_path(name: str) -> Path:
    """M42.jpg -> M42-1.jpg -> M42-2.jpg ... so an upload never overwrites a photo."""
    dest = ASTRO_DIR / name
    n = 1
    while dest.exists():
        dest = ASTRO_DIR / f"{Path(name).stem}-{n}{Path(name).suffix}"
        n += 1
    return dest


@app.get("/health")
def health():
    if not os.access(ASTRO_DIR, os.W_OK):
        raise HTTPException(503, "astro dir not writable")
    return {"status": "ok"}


@app.post("/upload")
async def upload(file: UploadFile):
    name = Path(file.filename or "").name  # strip any "../" path tricks
    if not name or name.startswith("."):
        raise HTTPException(400, "bad filename")

    tmp = INCOMING / f"{uuid.uuid4().hex}.part"
    size = 0
    with tmp.open("wb") as f:
        while chunk := await file.read(1024 * 1024):
            f.write(chunk)
            size += len(chunk)

    # Only a complete file ever appears under its real name.
    dest = free_path(name)
    tmp.rename(dest)
    return {"filename": dest.name, "bytes": size}

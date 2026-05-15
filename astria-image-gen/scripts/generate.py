#!/usr/bin/env python3
"""Generate images via Astria using a personal fine-tuned tune (clone).

Usage:
    python3 generate.py "a photo of ohwx man surfing at sunset" [--num 2] [--tune 1234567]

Reads ASTRIA_API_KEY and ASTRIA_TUNE_ID from environment (or .env file in repo root).
Saves images to ./output/<timestamp>/ and prints their paths.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

API_BASE = "https://api.astria.ai"
POLL_INTERVAL_SECONDS = 5
POLL_TIMEOUT_SECONDS = 600


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        sys.exit(f"error: missing environment variable {name}")
    return value


def create_prompt(api_key: str, tune_id: str, text: str, num_images: int) -> dict:
    response = requests.post(
        f"{API_BASE}/tunes/{tune_id}/prompts",
        headers={"Authorization": f"Bearer {api_key}"},
        data={
            "prompt[text]": text,
            "prompt[num_images]": str(num_images),
            "prompt[super_resolution]": "true",
            "prompt[face_correct]": "true",
        },
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def fetch_prompt(api_key: str, tune_id: str, prompt_id: int) -> dict:
    response = requests.get(
        f"{API_BASE}/tunes/{tune_id}/prompts/{prompt_id}",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def wait_for_images(api_key: str, tune_id: str, prompt_id: int) -> list[str]:
    deadline = time.time() + POLL_TIMEOUT_SECONDS
    while time.time() < deadline:
        data = fetch_prompt(api_key, tune_id, prompt_id)
        images = data.get("images") or []
        if images:
            return images
        time.sleep(POLL_INTERVAL_SECONDS)
    sys.exit(f"error: prompt {prompt_id} did not complete within {POLL_TIMEOUT_SECONDS}s")


def download(url: str, dest: Path) -> None:
    response = requests.get(url, stream=True, timeout=120)
    response.raise_for_status()
    with dest.open("wb") as fh:
        for chunk in response.iter_content(chunk_size=8192):
            fh.write(chunk)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent.parent
    load_env_file(repo_root / ".env")
    load_env_file(repo_root / "astria-image-gen" / ".env")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", help="text prompt; include your tune's trigger word (e.g. 'ohwx man')")
    parser.add_argument("--num", type=int, default=1, help="number of images (default 1)")
    parser.add_argument("--tune", help="override ASTRIA_TUNE_ID")
    parser.add_argument("--output-dir", default=None, help="override output directory")
    args = parser.parse_args()

    api_key = require_env("ASTRIA_API_KEY")
    tune_id = args.tune or require_env("ASTRIA_TUNE_ID")

    print(f"→ submitting prompt to tune {tune_id}: {args.prompt!r}")
    created = create_prompt(api_key, tune_id, args.prompt, args.num)
    prompt_id = created["id"]
    print(f"→ prompt {prompt_id} queued, polling for images…")

    image_urls = wait_for_images(api_key, tune_id, prompt_id)
    print(f"→ {len(image_urls)} image(s) ready")

    stamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    out_dir = Path(args.output_dir) if args.output_dir else repo_root / "astria-image-gen" / "output" / stamp
    out_dir.mkdir(parents=True, exist_ok=True)

    saved: list[Path] = []
    for index, url in enumerate(image_urls, start=1):
        dest = out_dir / f"{prompt_id}-{index}.jpg"
        download(url, dest)
        saved.append(dest)

    print("\nSaved:")
    for path in saved:
        print(f"  {path}")


if __name__ == "__main__":
    main()

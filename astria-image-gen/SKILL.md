---
name: astria-image-gen
description: Generate images with Astria using the user's personal fine-tuned tune (clone). Use when the user asks to "generate an image", "create a photo of me", "haz una foto", "genera una imagen", or similar. The trigger word for the user's tune must be included in the prompt (default: `ohwx`).
---

# Astria image generation

This skill calls Astria's image API using a fine-tuned tune ("clone") trained on the user's face. It submits a prompt, polls until images are ready, and saves them locally.

## Prerequisites

Environment must provide:
- `ASTRIA_API_KEY` — Astria API key
- `ASTRIA_TUNE_ID` — numeric tune ID of the user's clone

Both can live in `astria-image-gen/.env` (which is gitignored) or as real environment variables.

Install the runtime dependency once:

```
pip install -r astria-image-gen/requirements.txt
```

## How to invoke

When the user asks for an image, run:

```
python3 astria-image-gen/scripts/generate.py "<prompt text>" [--num N] [--tune TUNE_ID]
```

- Always include the user's trigger word in the prompt (default `ohwx`, e.g. `ohwx man`). If you don't know it, ask before running.
- Default `--num 1`. Increase only if the user asks for several variations.
- The script prints saved file paths. Surface them to the user with the `SendUserFile` tool so they actually appear in chat — do not just mention the paths.

## Prompt tips for face tunes

- Always anchor the subject with the trigger word + class noun: `ohwx man …` / `ohwx woman …`.
- Add concrete style cues (lighting, lens, location) rather than vague adjectives.
- For portraits, `face_correct` and `super_resolution` are already enabled in the script — no need to add them in the prompt.

## After generation

1. Show the user the generated images via `SendUserFile` with a short caption.
2. If results aren't what they wanted, offer to rerun with prompt adjustments rather than silently retrying.

# astria-image-gen

Generate images via [Astria](https://astria.ai) using a personal fine-tuned tune ("clone").

Ships with:
- `scripts/generate.py` — CLI to submit a prompt, poll for results, and download images.
- `SKILL.md` — instructions so Claude Code can invoke the CLI when asked for images.

## Setup

1. Install deps:
   ```
   pip install -r requirements.txt
   ```
2. Copy `.env.example` → `.env` and fill in your values:
   ```
   ASTRIA_API_KEY=sk_...
   ASTRIA_TUNE_ID=1234567
   ```
3. Test:
   ```
   python3 scripts/generate.py "ohwx man, cinematic portrait, 50mm lens, golden hour"
   ```

Images are saved under `output/<utc-timestamp>/`.

## Notes

- `output/` and `.env` are gitignored at the repo root.
- The script enables `face_correct` and `super_resolution` by default — good for portraits, override the script if you need raw outputs.
- Your tune's trigger word (default `ohwx`) **must** appear in every prompt.

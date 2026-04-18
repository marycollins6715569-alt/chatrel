# Contributing to ChatRel

Thanks for wanting to help make this better. A few notes to save us both time.

## What kinds of contributions are most valuable

1. **New lexicons** — especially non-Chinese (English, Japanese,
   Spanish, Korean …). Each should mirror the structure in
   `src/chatrel/lexicons/*.py` and cite the theoretical source. Open an
   issue first if you're adding a new framework category.
2. **New adapters** — WhatsApp, iMessage, Discord, Line, KakaoTalk, etc.
   See `src/chatrel/adapters/generic.py` for the minimum interface
   (return a `Chat`).
3. **Validation data** — if you have access to ground-truth ECR-R or
   satisfaction scores paired with chat exports (even from a research
   study), please open an issue. This is the single biggest weakness of
   the project.
4. **False-positive reports** — the lexicons have been iterated on real
   data, but every new language/context brings new edge cases. Report
   them and we'll document or fix.

## What's probably out of scope

- Bundled decryption for WeChat or any platform. ChatRel consumes
  canonical JSON and expects you to get it there yourself.
- Hosted / web-based versions that ingest others' chat data. This
  project is deliberately local-only.
- Generative LLM features that could hallucinate relationship insights.
  Retrieval-based helpers are welcome.

## Dev setup

```bash
git clone https://github.com/marycollins6715569-alt/chatrel.git
cd chatrel
python -m venv .venv && source .venv/bin/activate  # or Scripts\activate on Windows
pip install -e ".[dev]"
python -m pytest
```

## Making a change

1. Open an issue describing what you plan to change (for non-trivial
   work).
2. Fork, branch, commit with clear messages.
3. `pytest` must pass.
4. If you add a new lexicon category, update
   [`docs/methodology.md`](docs/methodology.md) with the citation.
5. Open a PR against `main`.

## Lexicon style

- One set per category, typed as `set[str]`.
- Phrases preferred over single characters (single chars produce
  false positives — see `docs/lexicons.md` for documented exclusions).
- Add an in-file comment explaining any non-obvious exclusion.
- Alphabetical or thematic ordering inside a set is fine; consistency
  per file is preferred.

## Ethics reminder

Every sample / test fixture in this repo must be synthetic or fully
anonymized. **Do not commit real chat data, even if you've obfuscated
identifiers.** We will ask PRs to prove they comply.

## License

By contributing you agree your work is licensed under MIT.

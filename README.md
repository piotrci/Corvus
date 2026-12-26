# Corvus — Daily Spot-the-Lie

A zero-build static web game originally created in Gemini and migrated from Google Sites for ongoing development and GitHub Pages hosting.

Professor Corvus presents **3 statements** per question — two true facts and one subtle lie. Spot the lie before the **25-second** timer drains to climb higher in altitude telemetry.

## Project Structure

```text
.
├── .github/workflows/
│   └── pages.yml          # GitHub Actions workflow to deploy to GitHub Pages
├── assets/
│   └── favicon.svg        # Raven icon favicon
├── css/
│   └── styles.css         # Theme tokens, layout, animations, and responsive styles
├── js/
│   ├── app.js             # Main controller: cloud/local vault, AI & archive forge, UI & events
│   ├── audio.js           # Synthesized Web Audio sound effects (SoundFX)
│   ├── mascot.js          # Professor Corvus animated SVG mascot generator
│   ├── rng.js             # Deterministic daily RNG helpers (FNV-1a hash + Mulberry32)
│   ├── scoring.js         # Score calculation, tiers, altitude zones, ranks, and quotes
│   ├── trivia-bank.js     # Built-in 6 categories × 14 fact-checked starter puzzles (84 total)
│   └── visuals.js         # Starfield and particle burst canvas animations
├── index.html             # App shell and modal markup
├── .gitignore
└── README.md
```

## Local Development

Because the app uses native ES modules (`<script type="module">`), serve it over HTTP rather than opening `index.html` via `file://`:

```bash
python3 -m http.server 8000
```

Then visit <http://localhost:8000>.

No bundler, Node.js, or build step is required.

## Live Question Forge & Optional Cloud Sync

- **Built-in Starter Bank:** 84 puzzles (6 categories × 14) work immediately offline.
- **Zero-Key Public Archives:** In **Auto** or **Live Public Archives** mode (configurable in **Vault → API Settings**), Corvus automatically pulls fresh puzzles from OpenTDB, The Trivia API, and Wikipedia with no API key required.
- **Optional Gemini API (BYOK):** Users can supply their own Gemini API key in **Vault → API Settings** (stored only in the browser's `localStorage`).
- **Optional Firebase Sync:** Firebase imports remain wired to activate only if `__firebase_config` is provided by a host environment; on GitHub Pages, progress and forged puzzles persist in `localStorage`.

## Publishing with GitHub Pages

This repository includes [.github/workflows/pages.yml](.github/workflows/pages.yml), which deploys the static site automatically on every push to `main`.

To finish enabling GitHub Pages in GitHub:

1. Ensure the repository is **Public** (or your GitHub account has a plan that supports Pages on private repositories).
2. Go to **Settings → Pages**.
3. Under **Build and deployment → Source**, select **GitHub Actions**.
4. Push to `main` (or manually run **Actions → Deploy to GitHub Pages → Run workflow**).

Your site will be published at `https://piotrci.github.io/Corvus/`.

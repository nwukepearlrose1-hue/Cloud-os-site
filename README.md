# Cloud-os-site

A small three-page static website built for the Cloud OS module of Operating Systems Design (CCIS-673).
It is hosted on **Cloudflare Workers (static assets, Free plan)** and deployed automatically from this
GitHub repository. Cloudflare is used in place of Azure Static Web Apps with the instructor's permission.

**Live site:** [https://cloud-os-site.pearlrose-nwuke.workers.dev]

## Pages

- `index.html`: project introduction
- `progress.html`: assignment checklist and an interactive progress tracker
- `architecture.html`: how a request reaches the site, and what Cloudflare manages vs. what I manage
- `404.html`: custom page for unknown URLs (served with HTTP status 404)

## Folder layout

```
Cloud-os-site/
├── public/              # everything served to visitors
│   ├── index.html
│   ├── progress.html
│   ├── architecture.html
│   ├── 404.html
│   ├── style.css        # shared styles
│   ├── script.js        # progress tracker (validates input 0–5)
│   └── _headers         # security headers: X-Content-Type-Options, X-Frame-Options
├── wrangler.json        # serve ./public; use 404.html for missing paths
└── README.md
```

## Local test

**Option A: same behavior as Cloudflare** (needs Node.js):
```bash
npx wrangler dev
```
Open http://localhost:8787.

**Option B: quick preview** (needs Python only):
```bash
cd public
python3 -m http.server 8000
```
Open http://localhost:8000. This server shows its own error page instead of `404.html`, and ignores `_headers`.

Test checklist:
1. Click every navigation link on every page.
2. On the Progress page, enter 3 and click **Update** (should show 60%). Then try 7 and an empty box (should show an error).
3. Visit `/does-not-exist`: the custom 404 page appears. With Option A, `curl -I http://localhost:8787/does-not-exist` shows `404 Not Found`.
4. `curl -I http://localhost:8787/` shows `x-content-type-options: nosniff` and `x-frame-options: DENY`.

## Deployment

Pushing to `main` triggers a Cloudflare build that publishes `public/` over HTTPS.
Pull requests and other branches get their own preview deployment, separate from production.

## Notes

Only public or synthetic content is included. No credentials, student ID, account IDs or personal
contact information are stored in this repository.udent ID, or personal contact information is stored in this repository.

---

## Assignment 2: Small ML model API

`public/predict.html` sends JSON to `POST /api/predict`, which runs a small linear model and returns a prediction.
A Cloudflare Worker (`src/index.js`) handles `/api/*`; every other path is still served from `public/`.

```
Browser form → HTTPS /api/predict → Cloudflare Worker (V8 isolate) → bundled src/model.json → JSON prediction
```

### Added files

| Path | Purpose |
|---|---|
| `training/train.py` | Synthetic data (seed 42), fixed 80/20 split, least-squares fit on train only, mean baseline, test MAE; writes `src/model.json` |
| `requirements.txt` | Python dependency versions |
| `src/model.json` | Versioned model: feature names and order, allowed ranges, preprocessing, seed, intercept, weights, metrics |
| `src/index.js` | `GET /api/health`, `POST /api/predict` with input validation; other paths → static files |
| `public/predict.html` | Form with loading, success and error states |
| `tests/api_tests.sh` | 10 API test cases (5 valid, 5 invalid) |
| `tests/compare_local.py` | Deployed vs. local predictions (tolerance 0.01 ms) |
| `tests/latency.sh` | 1 first request + 10 later requests, median |
| `package.json` | Wrangler (Cloudflare CLI) for local testing |

### Train and test locally

```bash
pip install -r requirements.txt
python training/train.py        # Model MAE 6.25 ms vs. baseline 48.88 ms
npm install
npx wrangler dev                # http://localhost:8787 → Predictor page
bash tests/api_tests.sh http://localhost:8787
```

### API input schema

`POST /api/predict` with exactly `{"concurrency": <1–100>, "payload_kb": <1–1000>}` (finite numbers).
Valid → `200 {"prediction", "units": "ms", "modelVersion"}`. Anything else → `400 {"error", "modelVersion"}`.

The data is synthetic: the model recovers the formula that generated it and does not predict real cloud latency.
No secrets or keys are used anywhere; the API is intentionally public because the model and data are toy examples.

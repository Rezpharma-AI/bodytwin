# Bodytwin as a private research service for RezpharmaAI

Research only. Models were trained and validated on synthetic Synthea data. Nothing here
is clinically validated and the output is not for patient care. RezpharmaAI already adds
the same notice to every response (`api_server._bodytwin_call`).

## How it fits

```
browser -> your domain (DirectAdmin web server, TLS) -> RezpharmaAI api :8000
                                                          | POST /api/v1/research/bodytwin/{task}  (JWT)
                                                          v
                                          bodytwin :8100  (private, X-API-Key, no published port)
```

RezpharmaAI already contains the client. This folder is the matching server:
`POST /v1/predict/{task}`, header `X-API-Key`, body `{"model": optional, "features": {...}}`.

| Task | Status |
|---|---|
| `bp-control` | Implemented. Returns P(controlled at next visit) and the persistence reference rate. |
| `hba1c-loss-of-control` | Not implemented (501). No such model exists in bodytwin yet. |

Models: `full` (default, 11 features) and `bp_only` (sbp, dbp). Required for `full`: sbp, dbp,
sbp_mean_hist, dbp_mean_hist, visit_idx, days_since_first, age, antihtn_count. `bmi` and `egfr`
may be null (median-imputed as in training; the response lists `imputed_features`). Out of range,
unknown or contradictory features (e.g. `controlled` disagreeing with sbp/dbp) return 422.

Read the number against the persistence reference, not on its own: in validation the full model
was only marginally more accurate than carrying the current status forward (see the closure doc).

## 1. Export the models (on your Windows machine, Run B folder)

```powershell
cd D:\bodytwin\body-twin_15k
mkdir serve
copy <these files> serve\       # train_export.py, bodytwin_service.py, requirements-serve.txt, Dockerfile, test_service.py
python serve\train_export.py
```
It checks the dataset against its manifest hash, fits both models on all of Run B and writes
`serve\artifacts\` (model files, `manifest.json` with dataset/cohort hashes, scikit-learn version).

## 2. Copy to the Linux host

Copy the `serve` folder (including `artifacts`) next to the RezpharmaAI checkout, e.g.
`/srv/bodytwin/serve`. The service refuses to start if a model file's hash or the installed
scikit-learn version does not match the manifest.

## 3. Secrets (on the host, not in git)

```bash
cd /srv/rezpharmaai
printf 'BODYTWIN_API_KEY=%s\nBODYTWIN_SKLEARN_VERSION=%s\n' "$(openssl rand -hex 32)" \
  "$(python3 -c "import json;print(json.load(open('/srv/bodytwin/serve/artifacts/manifest.json'))['sklearn_version'])")" >> .env
chmod 600 .env
```

## 4. Compose

Merge `docker-compose.rezpharma-snippet.yml` into RezpharmaAI's `docker-compose.yml`, then
`docker compose up -d --build bodytwin api`. Check from inside the network:

```bash
docker compose exec api python -c "import urllib.request;print(urllib.request.urlopen('http://bodytwin:8100/health').read())"
```

## 5. Domain (DirectAdmin)

Expose only the RezpharmaAI API through the domain; never bodytwin. In DirectAdmin's custom
web-server configuration for the domain (menu name depends on your DirectAdmin version and on
Apache vs nginx), add a reverse proxy to `127.0.0.1:8000`. Apache example:

```
ProxyPreserveHost On
ProxyPass        /api/ http://127.0.0.1:8000/api/
ProxyPassReverse /api/ http://127.0.0.1:8000/api/
```
Publish the API container as `127.0.0.1:8000:8000` (loopback only) so it is reached via the proxy.
Keep TLS on at the domain.

## Things to check in RezpharmaAI before going live

- Its `docker-compose.yml` uses `build: .` but the repository contains no Dockerfile.
- The compose file does not set `DATABASE_URL`, `JWT_SECRET` or `REDIS_URL`, which `api_server.py`
  needs; it also starts uvicorn with its own port, not `main.py`.
- `/api/v1/research/bodytwin/{task}` requires a valid JWT. No patient identifiers should be sent;
  the service accepts numeric features only and does not log request bodies.

## Tests

`python -m pytest serve\test_service.py` (needs `pip install pytest httpx`, and `serve\artifacts`).

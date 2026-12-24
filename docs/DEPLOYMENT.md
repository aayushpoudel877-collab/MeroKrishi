# Local deployment and verification

The BIT guidelines accept deployment on a local server. The Compose demo serves React and the API on one origin at `127.0.0.1:8000` with PostgreSQL on Docker's private network. The first build needs registry and package access. The database volume persists accounts, recommendations, observations and forecasts.

## Start, check and stop

```sh
docker compose -f compose.demo.yml up --build --wait
docker compose -f compose.demo.yml ps
docker compose -f compose.demo.yml logs web
docker compose -f compose.demo.yml down
```

Create `.env` from `.env.example` first. Keep the database password and JWT secret private. If port 8000 is already taken, change the host side of the mapping in `compose.demo.yml` and open the corresponding URL. Leave the internal port at 8000.

## Administrator access

Register the intended account via the dashboard. From an authorized operator terminal, run the following command, then substitute the account's actual email in the SQL statement. Sign out and back in after promotion so the dashboard refreshes the role.

```sh
docker compose -f compose.demo.yml exec postgres psql -U merokrishi -d merokrishi
```

```sql
UPDATE users SET role = 'admin' WHERE email = 'administrator@example.com';
```

The expected result is `UPDATE 1`. Give this role only to the account responsible for verified market-price imports. Follow the [CSV import guide](PRICE_DATA_IMPORT.md). The administration page can display the verified crop artifact’s benchmark accuracy and baseline comparison. Rebuild the demo image to rerun crop training from source. Run `python -m scripts.train_price_models` from `backend/` to train and compare price candidates offline.

## Test evidence

| Test | Expected observation | Evidence |
|---|---|---|
| Database bootstrap | Migration and historical import succeed | Compose logs and readiness endpoint |
| Crop recommendation | Three ranked crops, saved under the signed-in account | API tests and HTTP demo smoke |
| Account separation | A farmer can retrieve only their own history | Backend integration tests |
| Price history | Four bundled grades, 10,734 source observations | HTTP demo smoke |
| Stale forecast | Default request reports stale data; explicit demo returns seven historical dates | API tests and HTTP demo smoke |
| Admin upload | Malformed rows or conflicts reject the entire upload; a farmer receives HTTP 403 | Backend API tests |
| Frontend build | React production files load from the same origin as the API | Docker build and HTTP demo smoke |

Run `python backend/scripts/smoke_demo.py` against a fresh demo database with the server running. The smoke test registers a dedicated test account and creates saved records. For the submission record, capture the Actions run URL, date, test counts, browser and viewport, screenshots, and the locally measured inference latency.

The [Docker and Chromium verification run](https://github.com/aayushpoudel877-collab/MeroKrishi/actions/runs/47617739005) includes four screenshots under the `demo-screenshots` artifact. They show market prices, the historical forecast, crop advice and the Nepali mobile view.

## Public hosting

The Compose demo binds to loopback. Public hosting needs a host, TLS, abuse controls, tested backups and a verified price-data update process. Protect account recovery, administrative access and deployment secrets before inviting public users.

### Keep accounts on the Vercel site

Without a database, the Vercel site keeps accounts in a temporary file that is lost whenever the site goes to sleep. To keep them:

1. In the Vercel dashboard, open the project and choose **Storage**. Create a PostgreSQL database (Neon has a free plan) in Washington, D.C. (`iad1`), where the site runs, and connect it to the project. The first price import makes about 2,000 small writes, which take too long if the database is far away.
2. Redeploy. The first visit creates the tables.
3. Register your account on the site, then run the `UPDATE` statement from [Administrator access](#administrator-access) in the database's SQL editor. Sign out and back in.

# Job feed

A small Python feed over 325 fictional job posts. Requires Python 3.10+.

## Tests

Install pytest with `python3 -m pip install pytest`, then run `python3 -m pytest -q`.

## Backend

Run `python3 -m jobfeed.api` from this directory (default: 127.0.0.1:8000).
Optional flags: `--host 0.0.0.0 --port 8000`.

Example: `curl 'http://127.0.0.1:8000/jobs?city=Pune&q=analyst'`.
`city` matches canonical city names or aliases, ignoring case and surrounding spaces.
`q` is a case-insensitive title substring. Empty filters match everything.
`fresher_only` defaults to `true`; use `false` to include experienced jobs.
Responses are JSON arrays, sorted by `posted_on` descending (ties preserve input order).
Unknown paths return 404; invalid `fresher_only` values return 400, both as JSON.

Duplicates retain the first company/title/canonical-city match before eligibility filtering.
Fresher eligibility comes from the experience field, not the job title.
The server loads the dataset once at startup; restart it after changing the data.
The standard-library server is for local development; Vercel runs the API as serverless functions.

## Frontend

The same command (`python3 -m jobfeed.api`) serves the frontend at http://127.0.0.1:8000/.
No Node packages or frontend build step are required. The page uses `/jobs` for results
and `/cities` for normalized locations from the fresher feed. Search and city filters
are reflected in the URL. Results show 12 cards at a time, with a button to show more.
The demo labels its fictional data and example links; these are not live applications.
Vercel configuration is included; see deployment instructions below.

## Deploy frontend and backend together on Vercel

1. Push this entire project to GitHub, including `api/`, `jobfeed/`, `data/`,
   `frontend/`, `vercel.json`, `.python-version` and `requirements.txt`.
2. Import the repository in Vercel. Set Root Directory to the project root
   (the directory containing `vercel.json`), **not** `frontend/`.
3. Select framework preset **Other**. `vercel.json` sets the Output Directory to
   `frontend` and disables install/build commands because no frontend build is needed.
   Remove conflicting dashboard overrides. No environment variables are required.
4. Deploy. On the returned domain, check `/`, `/jobs?city=Pune&q=analyst`, and `/cities`.
   Search, select a city, and reload a filtered URL to verify the complete flow.

Vercel serves `frontend/` as static files and discovers the Python handlers in
`api/jobs.py` and `api/cities.py`. Rewrites preserve the assignment's `/jobs`
endpoint and the frontend's `/cities` request; `/api/jobs` and `/api/cities` also work.
Both use the same feed logic as local development. The function bundle includes
`data/jobs.json`; each function instance loads it on initialization. Data is read-only:
commit data changes and redeploy to update listings. No database or persistent server
is needed. Python 3.12 is selected through `.python-version`.

If you use the Vercel CLI, run `vercel` from the project root for a preview deployment,
then `vercel --prod` for production after checking the preview. A Vercel account is
required. The configuration has been checked locally; a live deployment must still
be verified on Vercel.

Reference: https://vercel.com/docs/functions/runtimes/python/api-directory

# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.

```bash
pip install pytest && pytest -q        # 9 tests
python server.py                       # http://localhost:8000/jobs?city=Pune&q=analyst
```

`GET /jobs` params: `city` (aliases/case ok: `bangalore` = `Bengaluru`), `q` (title contains, case-insensitive),
`fresher_only` (default `true`). Returns a JSON list sorted newest first. See `NOTES.md` for what changed.

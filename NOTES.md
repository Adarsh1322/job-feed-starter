# NOTES
- **Broke:** `min_years` took the *last* number ("0-2 yrs" -> 2, "1-3 years" -> 3) so freshers vanished; it now takes `min()`. City aliases were looked up case-sensitively ("Bangalore" missed); lookup is now lowercased and whitespace-collapsed.
- **Broke:** `dedupe` keyed on raw company/title/city. It now compares lowercased fields, alias-normalised city and the URL with `utm_*`/gclid/fbclid stripped. Result: exactly the 25 reposts (J301-J325) go, 300 posts stay.
- **Also broke (not in ISSUE):** bare `pytest -q` couldn't import `jobfeed`. Added `pytest.ini` (`pythonpath = .`); the tests are unchanged. `load()` now resolves `data/jobs.json` from the package, not the cwd.
- **Added:** `search()` (city alias/case-insensitive, title substring, newest first) + stdlib `GET /jobs?city=&q=&fresher_only=` (`api/jobs.py`, Vercel-ready; `python server.py` locally) + `tests/test_search.py`.
- **Threw away:** deduping on company+title+city alone. In this data that removes 94 posts: the 25 reposts plus 69 genuinely different ones (only 8 companies x 10 titles x 7 cities), so the URL has to be part of the key.
- **Threw away:** Flask/FastAPI. No dependencies means nothing to pin and the same handler runs locally and on Vercel.
- **Limits:** 17 "Senior Software Engineer" posts say "Fresher" and stay in the feed. Fresher status comes from `experience` only, and filtering on title would be guessing. No pagination, no input caching beyond one load per process. Title casing ("DATA ANALYST") is left as posted.

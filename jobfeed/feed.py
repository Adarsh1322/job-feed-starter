"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")
TRACKING_PARAMS = {"gclid", "fbclid"}

def load(path=DEFAULT_PATH):
    with open(path) as f:
        return json.load(f)

def _clean(text):
    """Trim and collapse inner whitespace; None -> ''."""
    return " ".join((text or "").split())

def normalize_city(city):
    c = _clean(city)
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def canonical_url(url):
    """Same link with tracking params (utm_*, gclid, ...), fragment and trailing slash removed."""
    if not url:
        return ""
    p = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(sorted(query)), ""))

def _dedupe_key(j):
    return (_clean(j.get("company")).lower(), _clean(j.get("title")).lower(),
            normalize_city(j.get("city")).lower(), canonical_url(j.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring case,
    city aliases and tracking params. The first listing wins."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean feed filtered by city (alias/case-insensitive) and title substring, newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and _clean(city):
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and _clean(role_contains):
        q = _clean(role_contains).lower()
        pool = [j for j in pool if q in _clean(j.get("title")).lower()]
    return sorted(pool, key=lambda j: j.get("posted_on") or "", reverse=True)

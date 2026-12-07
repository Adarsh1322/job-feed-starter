import json, threading, urllib.request
from http.server import ThreadingHTTPServer

from jobfeed.feed import load, dedupe, fresher_feed, search, min_years, normalize_city

JOBS = load()


def test_data_has_25_tracking_reposts_and_nothing_else_is_dropped():
    assert len(dedupe(JOBS)) == 300  # J301-J325 are utm reposts of earlier posts


def test_fresher_feed_counts():
    feed = fresher_feed(JOBS)
    assert all(min_years(j["experience"]) <= 1 for j in feed)
    assert {j["city"] for j in feed} <= {"Pune", "Bengaluru", "Mumbai", "New Delhi", "Gurugram", "Hyderabad", "Remote"}


def test_search_city_alias_and_query_case_insensitive():
    a = search(JOBS, city="bangalore", role_contains="ANALYST")
    b = search(JOBS, city="Bengaluru", role_contains="analyst")
    assert a == b and a
    assert all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in a)


def test_search_sorted_newest_first_and_fresher_toggle():
    res = search(JOBS)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)
    assert res == search(JOBS, city="", role_contains="  ")
    assert len(search(JOBS, fresher_only=False)) == 300 > len(res)


def test_edge_inputs():
    assert normalize_city("  navi   mumbai ") == "Mumbai"
    assert min_years("") is None and min_years(None) is None
    assert search([], city="Pune") == []


def test_http_endpoint():
    from api.jobs import handler
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{srv.server_port}/jobs?city=Pune&q=analyst"
        with urllib.request.urlopen(url) as r:
            body = json.load(r)
        assert r.status == 200 and body == search(JOBS, city="Pune", role_contains="analyst")
    finally:
        srv.shutdown()

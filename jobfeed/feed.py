"""Load, clean, and search the fictional job feed."""
import json
import re
from pathlib import Path

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip().casefold()
    return CITY_ALIASES.get(c, c.title())


def min_years(experience):
    """Smallest number of years accepted; fresher/internship means zero."""
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts zero or one years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def dedupe(jobs):
    """Keep the first company/title/canonical-city match, ignoring URLs."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().casefold(), j["title"].strip().casefold(),
             normalize_city(j["city"]).casefold())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return normalized copies, deduplicated before filtering, newest first."""
    wanted_city = normalize_city(city) if city and city.strip() else None
    role = role_contains.strip().casefold() if role_contains else ""
    matches = []
    for job in dedupe(jobs):
        canonical_city = normalize_city(job["city"])
        if fresher_only and not is_fresher(job):
            continue
        if wanted_city and canonical_city != wanted_city:
            continue
        if role not in job["title"].casefold():
            continue
        matches.append(dict(job, city=canonical_city))
    return sorted(matches, key=lambda job: job["posted_on"], reverse=True)


def fresher_feed(jobs):
    return search(jobs)

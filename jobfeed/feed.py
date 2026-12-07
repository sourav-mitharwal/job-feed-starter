"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = " ".join(city.split())
    key = c.casefold()
    return CITY_ALIASES.get(key, c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    normalized = [
        dict(j, city=normalize_city(j["city"]))
        for j in jobs
    ]
    fresh = [j for j in normalized if is_fresher(j)]
    return dedupe(fresh)

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs and return unique results, newest first."""

    normalized = [
        dict(job, city=normalize_city(job["city"]))
        for job in jobs
    ]

    if fresher_only:
        normalized = [
            job for job in normalized
            if is_fresher(job)
        ]

    if city and city.strip():
        target_city = normalize_city(city)
        normalized = [
            job for job in normalized
            if job["city"] == target_city
        ]

    if role_contains and role_contains.strip():
        query = role_contains.strip().casefold()
        normalized = [
            job for job in normalized
            if query in job["title"].casefold()
        ]

    newest_first = sorted(
        normalized,
        key=lambda job: job["posted_on"],
        reverse=True
    )

    return dedupe(newest_first)

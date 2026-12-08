"""
Capital One job listings, newest first.

capitalonecareers.com can't sort by date, but every job page shows a line like
"R249555 Posted 08/19/2026". This script:
  1. runs a keyword search and collects every job link (all result pages),
  2. opens each job page and reads the posted date,
  3. sorts newest first and prints a table + saves a CSV.

Setup:   pip install requests beautifulsoup4
Usage:   python capital_one_latest_jobs.py "data analyst"
         python capital_one_latest_jobs.py "data analyst" --days 30 --location "Remote"
         python capital_one_latest_jobs.py "data scientist" --max-pages 5
"""

import argparse
import csv
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://www.capitalonecareers.com"
SEARCH_URL = BASE + "/search-jobs"
HEADERS = {"User-Agent": "Mozilla/5.0 (personal job search script)"}
DATE_RE = re.compile(r"Posted\s+(\d{2}/\d{2}/\d{4})")

session = requests.Session()
session.headers.update(HEADERS)


def get_job_links(keyword, max_pages=10, delay=1.0):
    """Walk the search result pages and return {url: link_text}."""
    links = {}
    for page in range(1, max_pages + 1):
        resp = session.get(SEARCH_URL, params={"k": keyword, "p": page}, timeout=30)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        new = 0
        for a in soup.select('a[href*="/job/"]'):
            url = urljoin(BASE, a["href"]).split("?")[0]
            if url not in links:
                links[url] = a.get_text(" ", strip=True)
                new += 1
        print(f"Search page {page}: {new} new listings")
        if new == 0:  # ran out of pages
            break
        time.sleep(delay)
    return links


def _norm(s):
    """Lowercase and keep only letters/digits so titles can be compared."""
    return re.sub(r"[^a-z0-9]", "", s.lower())


def extract_title(soup, url):
    """The URL looks like /job/mclean/senior-data-analyst-card/1732/123...
    so the slug is a reliable copy of the title. Find the page heading that
    matches it; if none does, build the title from the slug itself."""
    slug = url.rstrip("/").split("/")[-3]
    slug_norm = _norm(slug)

    for tag in soup.find_all(["h1", "h2", "h3"]):
        text = tag.get_text(" ", strip=True)
        if text and len(text) < 150 and _norm(text) == slug_norm:
            return text

    # fallback: the slug, e.g. "senior-data-analyst-card" -> "Senior Data Analyst Card"
    return slug.replace("-", " ").title()


def get_job_details(url):
    """Open one job page and pull out the posted date, title and locations."""
    try:
        resp = session.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        return {"url": url, "title": "(failed to load)", "posted": None,
                "req_id": "", "location": str(e)}

    soup = BeautifulSoup(resp.text, "html.parser")
    text = soup.get_text(" ", strip=True)

    m = DATE_RE.search(text)
    posted = datetime.strptime(m.group(1), "%m/%d/%Y") if m else None

    req = re.search(r"\b(R\d{5,8})\b", text)
    title = extract_title(soup, url)

    loc = re.search(r"Primary Address\s+(.*?)\s+(?:Overview|Job Description|$)", text)
    location = loc.group(1)[:120] if loc else ""

    time.sleep(0.3)  # be polite to the site
    return {"url": url, "title": title, "posted": posted,
            "req_id": req.group(1) if req else "", "location": location}


def main():
    ap = argparse.ArgumentParser(description="Capital One jobs, newest first")
    ap.add_argument("keyword", help='search term, e.g. "data analyst"')
    ap.add_argument("--max-pages", type=int, default=10)
    ap.add_argument("--days", type=int, help="only jobs posted in the last N days")
    ap.add_argument("--location", help="only keep jobs whose location contains this text")
    ap.add_argument("--out", default="capital_one_jobs.csv")
    args = ap.parse_args()

    links = get_job_links(args.keyword, args.max_pages)
    print(f"\nFound {len(links)} listings. Reading posted dates...\n")

    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = list(pool.map(get_job_details, links.keys()))

    if args.location:
        jobs = [j for j in jobs if args.location.lower() in j["location"].lower()]
    if args.days:
        cutoff = datetime.now() - timedelta(days=args.days)
        jobs = [j for j in jobs if j["posted"] and j["posted"] >= cutoff]

    # newest first; jobs with no date found go to the bottom
    jobs.sort(key=lambda j: j["posted"] or datetime.min, reverse=True)

    for j in jobs:
        d = j["posted"].strftime("%Y-%m-%d") if j["posted"] else "unknown "
        print(f"{d}  {j['req_id']:<9}  {j['title'][:55]:<55}  {j['location'][:40]}")
        print(f"           {j['url']}")

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["posted", "req_id", "title", "location", "url"])
        for j in jobs:
            w.writerow([j["posted"].strftime("%Y-%m-%d") if j["posted"] else "",
                        j["req_id"], j["title"], j["location"], j["url"]])
    print(f"\nSaved {len(jobs)} jobs to {args.out}")


if __name__ == "__main__":
    main()

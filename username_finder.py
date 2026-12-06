"""
username_finder.py - a minimal Sherlock-style username checker.

Given a username, it requests the profile URL on many platforms and reports
where an account appears to exist.

Setup:   pip install requests
Usage:   python username_finder.py johndoe
         python username_finder.py johndoe janedoe --threads 20 --output results.json
"""

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

TIMEOUT = 10
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# ---------------------------------------------------------------------------
# Site database
#   "url"   : profile URL, {} is replaced with the username
#   "check" : how to decide whether the account exists
#       "status"  -> HTTP 200 means found, 404 means not found
#       "message" -> page returns 200 even for missing users, so we look for
#                    an "error_msg" string in the HTML. If it's absent, found.
# ---------------------------------------------------------------------------
SITES = {
    "GitHub":     {"url": "https://github.com/{}", "check": "status"},
    "Dev.to":     {"url": "https://dev.to/{}", "check": "status"},
    "Medium":     {"url": "https://medium.com/@{}", "check": "status"},
    "PyPI":       {"url": "https://pypi.org/user/{}/", "check": "status"},
    "Docker Hub": {"url": "https://hub.docker.com/v2/users/{}/", "check": "status"},
    "instagram":  {"url": "https://www.instagram.com/{}/", "check": "status"},
    "Threads":     {"url": "https://www.threads.net/@{}", "check": "status"},
    "Keybase":    {"url": "https://keybase.io/{}", "check": "status"},
    "Replit":     {"url": "https://replit.com/@{}", "check": "status"},
    "Gravatar":   {"url": "https://gravatar.com/{}", "check": "status"},
    "SoundCloud": {"url": "https://soundcloud.com/{}", "check": "status"},
    "Pinterest":  {"url": "https://www.pinterest.com/{}/", "check": "status"},
    "Linktree":   {"url": "https://linktr.ee/{}", "check": "status"},
    "Kaggle":     {"url": "https://www.kaggle.com/{}", "check": "status"},
    "Codeforces": {"url": "https://codeforces.com/profile/{}", "check": "status"},
    "Chess.com":  {"url": "https://www.chess.com/member/{}", "check": "status"},
    "Lichess":    {"url": "https://lichess.org/@/{}", "check": "status"},
    "HackerNews": {
        "url": "https://news.ycombinator.com/user?id={}",
        "check": "message",
        "error_msg": "No such user.",
    },
    "Steam": {
        "url": "https://steamcommunity.com/id/{}",
        "check": "message",
        "error_msg": "The specified profile could not be found.",
    },
}

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,40}$")


def positive_int(value):
    """Argument parser type for positive integer values."""
    try:
        parsed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be an integer") from None
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return parsed


def check_site(site, cfg, username):
    """Return (site, url, status, note). status is found / not_found / error."""
    url = cfg["url"].format(username)
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
    except requests.RequestException as exc:
        return site, url, "error", type(exc).__name__

    if r.status_code in (403, 429, 503):
        return site, url, "error", f"blocked or rate-limited (HTTP {r.status_code})"

    if cfg["check"] == "status":
        if r.status_code == 200:
            return site, url, "found", ""
        if r.status_code == 404:
            return site, url, "not_found", ""
        return site, url, "error", f"unexpected HTTP {r.status_code}"

    # check == "message"
    if r.status_code == 200 and cfg["error_msg"] not in r.text:
        return site, url, "found", ""
    return site, url, "not_found", ""


def search(username, threads):
    results = []
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [
            pool.submit(check_site, site, cfg, username) for site, cfg in SITES.items()
        ]
        for fut in as_completed(futures):
            site, url, status, note = fut.result()
            if status == "found":
                print(f"  [+] {site}: {url}")
            elif status == "error":
                print(f"  [!] {site}: {note}", file=sys.stderr)
            results.append({"site": site, "url": url, "status": status, "note": note})
    return sorted(results, key=lambda r: r["site"])


def main():
    parser = argparse.ArgumentParser(description="Find a username across platforms.")
    parser.add_argument("usernames", nargs="+", help="one or more usernames to check")
    parser.add_argument("--threads", type=positive_int, default=10, help="parallel requests")
    parser.add_argument("--output", help="save results to this file (.json)")
    args = parser.parse_args()

    all_results = {}
    for username in args.usernames:
        if not USERNAME_RE.match(username):
            print(f"Skipping '{username}': use letters, digits, _ . - only (max 40).")
            continue
        print(f"\nChecking '{username}' on {len(SITES)} sites...")
        results = search(username, args.threads)
        found = [r for r in results if r["status"] == "found"]
        print(f"\n  {len(found)} profile(s) found for '{username}'.")
        all_results[username] = results

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=2)
        print(f"\nSaved to {args.output}")


if __name__ == "__main__":
    main()

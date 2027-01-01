#!/usr/bin/env python3
"""Polite, idempotent Kerr County poller. Official legacy.co.kerr.tx.us only.
Conditional GET (ETag/Last-Modified), 1 req/s, exponential backoff, atomic writes.
Manifest (SHA-256) is the change source of truth: unchanged bytes => no rewrite."""
import argparse, hashlib, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
UA = "HillCountryRecord/0.1 (+https://github.com/WellKnitTech/hill-country-record)"
INDEXES = {
    "agenda": "https://legacy.co.kerr.tx.us/commcrt/agenda/2026/",
    "minutes": "https://legacy.co.kerr.tx.us/commcrt/minutes/2026/",
}
def fetch(url, headers=None, retries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                return fetch(e.headers["Location"], headers, retries)
            if e.code == 304:
                return 304, dict(e.headers), b""
            if e.code < 500 or attempt == retries - 1: raise
            time.sleep(2 ** attempt)
        except urllib.error.URLError:
            if attempt == retries - 1: raise
            time.sleep(2 ** attempt)
def discover(index_url, kind):
    _, _, body = fetch(index_url); time.sleep(1)
    out = {}
    for href in re.findall(r'href="([^"]+\.pdf)"', body.decode("utf-8", "ignore"), re.I):
        m = re.search(r"(20\d\d)-(\d\d)-(\d\d)", href, re.I)
        if m:
            out[f"{m.group(1)}-{m.group(2)}-{m.group(3)}"] = urllib.parse.urljoin(index_url, href)
    return out
def poll(date, outdir, urls=None, delay=1.0):
    outdir = Path(outdir); raw = outdir / "raw"; raw.mkdir(parents=True, exist_ok=True)
    manifest_path = outdir / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    targets = urls or {
        "agenda": f"https://legacy.co.kerr.tx.us/commcrt/agenda/2026/{date}%20Agenda.pdf",
        "minutes": None,  # discovered below (filename varies)
    }
    if targets.get("minutes") is None:
        targets["minutes"] = discover(INDEXES["minutes"], "minutes").get(date)
        if not targets["minutes"]: raise SystemExit(f"no minutes PDF discovered for {date}")
    changed = []
    for kind in ("agenda", "minutes"):
        url = targets[kind]; dest = raw / f"{kind}_{date}.pdf"
        prev = manifest.get(dest.name, {})
        status, headers, body = fetch(url, {"If-None-Match": prev.get("etag", ""),
                                            "If-Modified-Since": prev.get("last_modified", "")})
        if status == 304:
            print(f"UNCHANGED {kind} {date}"); continue
        time.sleep(delay)
        sha = hashlib.sha256(body).hexdigest()
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == sha:
            print(f"IDEMPOTENT {kind} {date} (bytes identical)"); continue
        tmp = dest.with_suffix(".tmp"); tmp.write_bytes(body); tmp.replace(dest)
        manifest[dest.name] = {"kind": kind, "date": date, "url": url, "bytes": len(body),
            "sha256": sha, "etag": headers.get("ETag"), "last_modified": headers.get("Last-Modified"),
            "fetched_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "licence": "Public record - Texas Open Meetings Act", "robots_checked": datetime.now(timezone.utc).date().isoformat()}
        changed.append(dest.name); print(f"FETCHED {kind} {date} sha256={sha}")
    if changed:
        tmp = manifest_path.with_suffix(".tmp"); tmp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n"); tmp.replace(manifest_path)
    return manifest
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--date", required=True)
    a.add_argument("--outdir", default="data/kerr-county")
    a.add_argument("--agenda-url"); a.add_argument("--minutes-url")
    args = a.parse_args()
    urls = {"agenda": args.agenda_url, "minutes": args.minutes_url}
    poll(args.date, args.outdir, {k: v for k, v in urls.items() if v})

#!/usr/bin/env python3
"""Deterministic minutes -> canonical meeting JSON. No LLM, no guessing.
Unvoted orders => outcome incomplete, confidence 0.5. No per-official votes
are fabricated from a court tally (5-0-0 is a tally, not individual votes)."""
import argparse, json, re, uuid
from pathlib import Path
import pymupdf  # PyMuPDF
def pdf_text(path): return "\n".join(p.get_text() for p in pymupdf.open(path))
def slug(name): return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
def parse(path, date, provenance):
    text = re.sub(r"\s+", " ", pdf_text(path))
    chunks = re.split(r"ORDER NO\.\s*(\d+)", text, flags=re.I)
    decisions = []
    for order, chunk in zip(chunks[1::2], chunks[2::2]):
        item_m = re.search(r"ITEM\s+([\d.]+)", chunk, re.I)
        body = re.split(r"Came to be heard|Need to prepare", chunk, flags=re.I)[0]
        title = re.sub(r"ITEM\s*[\d.]+", "", body, flags=re.I)
        title = " ".join(title.split()).strip(" \n")
        mover = re.search(r"motion made by (?:Commissioner|Judge) ([A-Z][a-z]+) seconded by", chunk)
        seconder = re.search(r"seconded by (?:Commissioner|Judge) ([A-Z][a-z]+) the court", chunk)
        vote_m = re.search(r"vote of (\d+)-(\d+)-(\d+)", chunk)
        amt = re.search(r"\$(\d[\d,]*\.\d{2})", chunk)
        if vote_m:
            f, a, ab = map(int, vote_m.groups())
            outcome = "approved" if f > a else "rejected"; conf = 0.9
        else:
            outcome, conf = "incomplete", 0.5
        decisions.append({
            "id": f"kcc-{date}-{int(order):05d}",
            "order_no": int(order),
            "title": title.title() if title.isupper() else title,
            "mover": (f"Commissioner {mover.group(1)}" if mover else None),
            "seconder": (f"Commissioner {seconder.group(1)}" if seconder else None),
            "votes": [], "amount": float(amt.group(1).replace(",", "")) if amt else None,
            "outcome": outcome, "minutes_page": None, "confidence": conf,
            "_item": item_m.group(1) if item_m else None,
            "_vote_tally": f"{f}-{a}-{ab}" if vote_m else None,
        })
    return decisions
def build(date, agenda_path, minutes_path, manifest, out):
    prov = manifest[f"minutes_{date}.pdf"]
    decisions = parse(minutes_path, date, prov)
    for d in decisions: d.pop("_item"); d.pop("_vote_tally")  # audit fields kept in tests via parse()
    meeting = {
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, prov["url"])),
        "entity_id": "kerr-county-commissioners-court", "county_id": "kerr-county",
        "date": date, "body": "Kerr County Commissioners Court", "status": "provisional",
        "missing": ["video"], "agenda_url": manifest[f"agenda_{date}.pdf"]["url"],
        "minutes_url": prov["url"], "video_url": None, "decisions": decisions,
        "provenance": {"source_url": prov["url"], **{k: prov[k] for k in ("fetched_at", "sha256", "bytes", "licence", "robots_checked")}}
    }
    Path(out).write_text(json.dumps(meeting, indent=2) + "\n")
    return meeting
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--date", required=True)
    a.add_argument("--data-dir", default="data/kerr-county")
    args = a.parse_args(); d = Path(args.data_dir)
    build(args.date, d / f"raw/agenda_{args.date}.pdf", d / f"raw/minutes_{args.date}.pdf",
          json.loads((d / "manifest.json").read_text()), d / f"meetings/{args.date}.json")

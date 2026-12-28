"""Prints where a program fell over, from the reports macOS keeps.   crash.py FOLDER"""
import glob
import json
import os
import sys

for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.ips")), key=os.path.getmtime)[-4:]:
    with open(f, encoding="utf-8") as r:
        head, _, body = r.read().partition("\n")
    d = json.loads(body)
    print("==", json.loads(head).get("app_name"), d.get("exception"), d.get("termination", {}).get("indicator"), d.get("asi"))
    images = [i.get("name", "?") for i in d.get("usedImages", [])]
    for part in [d.get("lastExceptionBacktrace")] + [t.get("frames") for t in d.get("threads", []) if t.get("triggered")]:
        for n, x in enumerate((part or [])[:60]):
            print(f"  {n:2} {images[x['imageIndex']]:32} {x.get('symbol', hex(x['imageOffset']))[:170]}")

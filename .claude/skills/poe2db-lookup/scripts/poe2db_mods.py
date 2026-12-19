#!/usr/bin/env python3
"""Dump the craftable modifier table (tiers, ilvl, weight) of a poe2db.tw item-class page.

The tier table on pages like https://poe2db.tw/us/Wands is rendered by JS from an
inline `new ModsView({...})` JSON blob, so WebFetch cannot see it. This reads the blob.

Usage: python3 -I poe2db_mods.py <PageName> [regex] [--group normal|desecrated|essence|corrupted|...]
  e.g. python3 -I poe2db_mods.py Rings "maximum Life|Fire Resistance"
       python3 -I poe2db_mods.py Body_Armours_int "Energy Shield"
       python3 -I poe2db_mods.py Wands --group desecrated
Output (TSV): affix  ilvl  weight  tier-name  family  text
Weight 1 usually means "unknown" (poe2db: weights cannot be read from game files).
"""
import html
import json
import re
import sys
import urllib.request


def load(page):
    req = urllib.request.Request(f"https://poe2db.tw/us/{page}", headers={"User-Agent": "Mozilla/5.0"})
    s = urllib.request.urlopen(req, timeout=30).read().decode("utf8")
    i = s.find("new ModsView(")
    if i < 0:
        sys.exit(f"no ModsView blob on {page} (not an item-class page? try e.g. Rings, Wands, Helmets_str)")
    obj, _ = json.JSONDecoder().raw_decode(s[i + len("new ModsView("):])
    return obj


def text(x):
    x = re.sub(r"<br\s*/?>", " / ", x, flags=re.I)  # hybrid mods are <br>-separated
    return html.unescape(re.sub(r"<[^>]+>", "", x)).replace("—", "-")


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    group = argv[argv.index("--group") + 1] if "--group" in argv else "normal"
    if group in args:
        args.remove(group)
    if not args:
        sys.exit(__doc__)
    obj = load(args[0])
    pat = re.compile(args[1], re.I) if len(args) > 1 else None
    gen = obj.get("gen", {"1": "Prefix", "2": "Suffix"})
    rows = obj.get(group) or []
    if not rows:
        sys.exit(f"group '{group}' empty; non-empty groups: {[k for k, v in obj.items() if isinstance(v, list) and v]}")
    rows = sorted(rows, key=lambda m: (str(m.get("ModGenerationTypeID")), m.get("ModFamilyList", [""])[0], int(m.get("Level") or 0)))
    for m in rows:
        t = text(m.get("str", ""))
        if pat and not pat.search(t):
            continue
        affix = gen.get(str(m.get("ModGenerationTypeID")), str(m.get("ModGenerationTypeID")))
        print("\t".join([affix, str(m.get("Level")), str(m.get("DropChance")), text(str(m.get("Name", ""))),
                         ",".join(m.get("ModFamilyList", [])), t]))


if __name__ == "__main__":
    main(sys.argv[1:])

"""Puts the ways to support the project from site/support.json into every README and into GitHub's own button.   support.py [--check]

    {"coffee": "https://buymeacoffee.com/…", "coins": [{"name": "Bitcoin (BTC)", "network": "Bitcoin", "address": "…", "qr": "btc"}, …]}

An address with a wrong letter costs somebody money, so every address is checked by the sum that it carries in itself.
"qr" is the name of a picture in site/img/support/. Without anything in the file there is no such part at all."""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "site", "support.json")
BEGIN, END = "<!-- support: made by tools/support.py -->", "<!-- /support -->"
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


# ---------------------------------------------------------------- is this an address, letter by letter?
def base58(text):
    n = 0
    for c in text:
        n = n * 58 + B58.index(c)
    return b"\0" * (len(text) - len(text.lstrip("1"))) + n.to_bytes((n.bit_length() + 7) // 8, "big")


def summed(text):
    """Bitcoin (1…, 3…), Tron (T…), Litecoin, Dogecoin: the last four bytes are a sum of the others."""
    raw = base58(text)
    return len(raw) == 25 and hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4] == raw[-4:]


def bech32(text):
    """Bitcoin (bc1…) and Litecoin (ltc1…)."""
    head, _, data = text.lower().rpartition("1")
    if text not in (text.lower(), text.upper()) or not head or any(c not in B32 for c in data):
        return False
    sum_ = 1
    for v in [ord(c) >> 5 for c in head] + [0] + [ord(c) & 31 for c in head] + [B32.index(c) for c in data]:
        top, sum_ = sum_ >> 25, (sum_ & 0x1ffffff) << 5 ^ v
        for i, g in enumerate((0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3)):
            sum_ ^= g if top >> i & 1 else 0
    return sum_ == (1 if data[0] == "q" else 0x2bc830a3)


def keccak(data):
    """Keccak-256 as Ethereum uses it; Python only has the later SHA-3, which pads in another way."""
    mask, state = (1 << 64) - 1, [0] * 25
    turn = lambda x, n: (x << n | x >> 64 - n) & mask if n else x
    data += b"\1" + b"\0" * ((-len(data) - 1) % 136)
    data = data[:-1] + bytes([data[-1] | 0x80])
    for at in range(0, len(data), 136):
        for i in range(17):
            state[i] ^= int.from_bytes(data[at + 8 * i:at + 8 * i + 8], "little")
        r = 1
        for _ in range(24):
            c = [state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20] for x in range(5)]
            state = [state[i] ^ c[(i + 4) % 5] ^ turn(c[(i + 1) % 5], 1) for i in range(25)]
            x, y, now = 1, 0, state[1]
            for t in range(24):
                x, y = y, (2 * x + 3 * y) % 5
                now, state[x + 5 * y] = state[x + 5 * y], turn(now, (t + 1) * (t + 2) // 2 % 64)
            state = [state[i] ^ ~state[i // 5 * 5 + (i + 1) % 5] & state[i // 5 * 5 + (i + 2) % 5] & mask for i in range(25)]
            for j in range(7):
                r = (r << 1 ^ (r >> 7) * 0x171) & 0xff
                if r & 2:
                    state[0] ^= 1 << (1 << j) - 1
    return b"".join(x.to_bytes(8, "little") for x in state)[:32]


def ethereum(text):
    """0x… for Ethereum, BNB Smart Chain, Polygon, Arbitrum, Base …: the capital letters are the sum."""
    plain = text[2:].lower()
    marks = keccak(plain.encode()).hex()
    return text == "0x" + "".join(c.upper() if int(m, 16) > 7 else c for c, m in zip(plain, marks))


def sure(address):
    """True: right to the last letter. None: such an address has no sum that we could check. False: it is wrong."""
    try:
        if re.fullmatch(r"0x[0-9a-fA-F]{40}", address):
            return None if address[2:] in (address[2:].lower(), address[2:].upper()) else ethereum(address)
        if re.match(r"(bc|ltc)1", address, re.I):
            return bech32(address)
        if re.fullmatch(r"[13TLMD][%s]{25,34}" % B58, address):
            return summed(address)
        if re.fullmatch(r"[%s]{32,44}" % B58, address):
            return None if len(base58(address)) == 32 else False        # Solana
    except ValueError:
        return False
    return None


# ---------------------------------------------------------------- the texts
def part(t, data, up):
    """The part of one README."""
    out = [BEGIN, '<a id="support"></a>', "", f"## {t['support_title']}", "", f"{t['support_text']} {t['support_gift']}", ""]
    if data["coffee"]:
        out += [f'<a href="{data["coffee"]}"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="{t["support_coffee"]}" height="48"></a>', ""]
    if data["coins"]:
        out += [f"| {t['support_coin']} | {t['support_network']} | {t['support_address']} | |", "| --- | --- | --- | --- |"]
        for c in data["coins"]:
            picture = f'<img src="{up}site/img/support/{c["qr"]}.svg" alt="{t["support_qr"]}" width="110">' if c.get("qr") else ""
            out.append(f"| **{c['name']}** | {c['network']} | `{c['address']}` | {picture} |")
        out += ["", t["support_warning"], ""]
    return "\n".join(out + [END])


def main():
    check, data = "--check" in sys.argv, json.load(open(DATA, encoding="utf-8"))
    for c in data["coins"]:
        good = sure(c["address"])
        if good is False:
            sys.exit(f"{c['name']}: {c['address']} is no right address")
        if good is None:
            print(f"{c['name']}: {c['address']} has no sum in itself, compare it with the eye")
        if c.get("qr") and not os.path.exists(os.path.join(ROOT, "site", "img", "support", c["qr"] + ".svg")):
            sys.exit(f"{c['name']}: the picture site/img/support/{c['qr']}.svg is missing")
    if data["coffee"] and not re.fullmatch(r"https://(www\.)?buymeacoffee\.com/[\w.-]+", data["coffee"]):
        sys.exit(f"{data['coffee']} is no page of Buy Me a Coffee")
    want, some = {}, bool(data["coffee"] or data["coins"])
    for f in [os.path.join(ROOT, "README.md"), *glob.glob(os.path.join(ROOT, "docs", "README.*.md"))]:
        lang = os.path.basename(f)[7:-3] or "en"
        t = json.load(open(os.path.join(ROOT, "site", "text", lang + ".json"), encoding="utf-8"))
        s = open(f, encoding="utf-8").read()
        s = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END) + "\n\n", "", s, flags=re.S)
        s = re.sub(r" · \[[^\]\n]*\]\(#support\)", "", s)
        if some:
            heads = [m.start() for m in re.finditer("^## ", s, re.M)]      # before "Taking part", which is the last but one
            s = s[:heads[-2]] + part(t, data, "" if lang == "en" else "../") + "\n\n" + s[heads[-2]:]
            nav = re.search(r"^\[\*\*[^\n]*", s, re.M)
            s = s[:nav.end()] + f" · [{t['nav_support']}](#support)" + s[nav.end():]
        want[f] = s
    button = os.path.join(ROOT, ".github", "FUNDING.yml")
    want[button] = "".join([f"buy_me_a_coffee: {data['coffee'].rstrip('/').rpartition('/')[2]}\n" if data["coffee"] else "",
                            'custom: ["https://bextun.github.io/FreeCAD-Eksen/#support"]\n' if data["coins"] else ""])
    for f, s in want.items():
        now = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
        if now == s:
            continue
        if check:
            sys.exit(f"{os.path.relpath(f, ROOT)} does not say what site/support.json says: run tools/support.py")
        if s:
            open(f, "w", encoding="utf-8").write(s)
        else:
            os.remove(f)
    print("ok:", "coffee" if data["coffee"] else "no coffee", "and", len(data["coins"]), "coins in", len(want) - 1, "READMEs")


if __name__ == "__main__":
    main()

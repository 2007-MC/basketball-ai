import urllib.request, hashlib
from pathlib import Path
from PIL import Image

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")
DATA = BASE / "data"

TARGETS = {
    "layup": [
        "https://aka.doubaocdn.com/l/5ugiP44tQ6",
        "https://aka.doubaocdn.com/l/4JKTFTqejh",
        "https://aka.doubaocdn.com/l/mzjLUq3jVB",
        "https://aka.doubaocdn.com/l/l4JYdvxeVl",
        "https://aka.doubaocdn.com/l/kOfRJ5kz8N",
        "https://aka.doubaocdn.com/l/1N68M70y2q",
        "https://aka.doubaocdn.com/l/ILYxLwKSho",
        "https://aka.doubaocdn.com/l/URRxgNfzZw",
        "https://aka.doubaocdn.com/l/OYq8EZ9nr5",
        "https://aka.doubaocdn.com/l/7sTL2HBfRo",
        "https://aka.doubaocdn.com/l/0U95dwUUmH",
        "https://aka.doubaocdn.com/l/6ACQZoxG9X",
        "https://aka.doubaocdn.com/l/MEXcPXAKGe",
        "https://aka.doubaocdn.com/l/qWNKrwYfg1",
        "https://aka.doubaocdn.com/l/TEj6OwBfxQ",
        "https://aka.doubaocdn.com/l/pXVyLuhWYj",
        "https://aka.doubaocdn.com/l/ackcrWhxtF",
        "https://aka.doubaocdn.com/l/BPX0uHQOrL",
        "https://aka.doubaocdn.com/l/c2ToUOY7UH",
        "https://aka.doubaocdn.com/l/7W7JPD8q9V",
        "https://aka.doubaocdn.com/l/qYrZBDqru0",
        "https://aka.doubaocdn.com/l/IHvYXxuGu4",
    ],
    "shooting": [
        "https://aka.doubaocdn.com/l/iypMuWU4ct",
        "https://aka.doubaocdn.com/l/jsF1PNHn1h",
        "https://aka.doubaocdn.com/l/kSuQHZnrrY",
        "https://aka.doubaocdn.com/l/St6zVOZLLc",
        "https://aka.doubaocdn.com/l/BY8Us5p05T",
        "https://aka.doubaocdn.com/l/g2c8RvyQHF",
        "https://aka.doubaocdn.com/l/r3IxZ4ayet",
        "https://aka.doubaocdn.com/l/9CPpdyakpS",
        "https://aka.doubaocdn.com/l/L3WnFYRJiI",
        "https://aka.doubaocdn.com/l/GMUWQ89ybP",
        "https://aka.doubaocdn.com/l/CfdD2oNEmT",
        "https://aka.doubaocdn.com/l/Q76bnsPsMj",
        "https://aka.doubaocdn.com/l/ETRTiLICPN",
        "https://aka.doubaocdn.com/l/f0azPotMav",
        "https://aka.doubaocdn.com/l/M61bamU5LQ",
        "https://aka.doubaocdn.com/l/AUcsCthBVg",
        "https://aka.doubaocdn.com/l/QzwMTgFocG",
        "https://aka.doubaocdn.com/l/kkrxn0LPsB",
        "https://aka.doubaocdn.com/l/dkR7v2npUJ",
    ],
    "dribbling": [
        "https://aka.doubaocdn.com/l/vGUsLD0MdD",
        "https://aka.doubaocdn.com/l/mfOMnp93GW",
        "https://aka.doubaocdn.com/l/CwLraYJElC",
        "https://aka.doubaocdn.com/l/G7LI9Lqok1",
        "https://aka.doubaocdn.com/l/8g1ReNB2Ee",
        "https://aka.doubaocdn.com/l/BIjI2mRVZh",
        "https://aka.doubaocdn.com/l/ZD1JLT5BN9",
        "https://aka.doubaocdn.com/l/sz1xir0aCI",
        "https://aka.doubaocdn.com/l/C6RZD3VKHS",
        "https://aka.doubaocdn.com/l/UPDaGMnSOv",
        "https://aka.doubaocdn.com/l/ZEVk9COUxW",
        "https://aka.doubaocdn.com/l/BgVNonYPeT",
        "https://aka.doubaocdn.com/l/DUUtyJI8bT",
        "https://aka.doubaocdn.com/l/F54uEGKUzk",
        "https://aka.doubaocdn.com/l/ePJqfFcuAk",
    ],
}


def max_index(folder):
    m = 0
    for p in folder.iterdir():
        if p.is_file() and p.suffix.lower() == ".jpg" and "_" in p.stem:
            try:
                m = max(m, int(p.stem.split("_")[-1]))
            except ValueError:
                pass
    return m


existing = {}
for cls in ("shooting", "dribbling", "layup"):
    for p in (DATA / cls).iterdir():
        if p.is_file():
            existing[hashlib.md5(p.read_bytes()).hexdigest()] = p.name

print(f"已有图片哈希: {len(existing)} 个\n")

for cls, urls in TARGETS.items():
    folder = DATA / cls
    start = max_index(folder) + 1
    idx = start - 1
    ok = dup = bad = 0
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
        except Exception as e:
            bad += 1
            print(f"  [下载失败] {u} -> {type(e).__name__}")
            continue

        h = hashlib.md5(data).hexdigest()
        if h in existing:
            dup += 1
            continue

        tmp = folder / f"__tmp{idx}.jpg"
        tmp.write_bytes(data)
        try:
            with Image.open(tmp) as im:
                im.verify()
            with Image.open(tmp) as im:
                im.load()
        except Exception:
            tmp.unlink(missing_ok=True)
            bad += 1
            continue

        idx += 1
        final = folder / f"{cls}_{idx:02d}.jpg"
        tmp.rename(final)
        existing[h] = final.name
        ok += 1

    print(f"{cls}: 新增 {ok} 张（{start} -> {idx}），重复 {dup}，失败 {bad}")

print("=" * 40)
total = 0
for cls in ("shooting", "dribbling", "layup"):
    n = sum(1 for p in (DATA / cls).iterdir() if p.is_file())
    total += n
    print(f"{cls:10s} {n:3d} 张")
print(f"{'合计':10s} {total:3d} 张")

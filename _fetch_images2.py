import urllib.request, hashlib
from pathlib import Path
from PIL import Image

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")
DATA = BASE / "data"

TARGETS = {
    "dribbling": [
        "https://aka.doubaocdn.com/l/8KBMLMF5zH",
        "https://aka.doubaocdn.com/l/HyPItYZuqk",
        "https://aka.doubaocdn.com/l/wc4gXHwtYt",
        "https://aka.doubaocdn.com/l/ixm38Xbrjm",
        "https://aka.doubaocdn.com/l/dlTjTVOKFM",
        "https://aka.doubaocdn.com/l/dqRZGpxQWi",
        "https://aka.doubaocdn.com/l/qqTyJn86Cg",
        "https://aka.doubaocdn.com/l/SxUbBj0qKK",
        "https://aka.doubaocdn.com/l/hirMfZTzt5",
        "https://aka.doubaocdn.com/l/y2gBPsxs6y",
        "https://aka.doubaocdn.com/l/qKZ2AWgRiY",
        "https://aka.doubaocdn.com/l/a5sHn4YsvV",
        "https://aka.doubaocdn.com/l/IKakQ5OrUg",
        "https://aka.doubaocdn.com/l/QI6n6mBfqm",
    ],
    "layup": [
        "https://aka.doubaocdn.com/l/dUAg3kWUNQ",
        "https://aka.doubaocdn.com/l/G9ICKRRZgK",
        "https://aka.doubaocdn.com/l/qHjY6MdvjA",
        "https://aka.doubaocdn.com/l/mbJUjQVj8J",
        "https://aka.doubaocdn.com/l/8UdBd9x5ob",
        "https://aka.doubaocdn.com/l/pTBp4cn09j",
        "https://aka.doubaocdn.com/l/5USFc39HdN",
        "https://aka.doubaocdn.com/l/12xayIrVUE",
        "https://aka.doubaocdn.com/l/tqBUiSSFir",
        "https://aka.doubaocdn.com/l/iZJVIM75ob",
        "https://aka.doubaocdn.com/l/yKFv91enBQ",
        "https://aka.doubaocdn.com/l/Gt0hfYlEkn",
        "https://aka.doubaocdn.com/l/nlINdRjggl",
        "https://aka.doubaocdn.com/l/rupG7i7Vtq",
        "https://aka.doubaocdn.com/l/AS8vXENSVk",
        "https://aka.doubaocdn.com/l/g7ls2JF4pc",
        "https://aka.doubaocdn.com/l/heQuvOHhzU",
        "https://aka.doubaocdn.com/l/ZUIpwzdltw",
        "https://aka.doubaocdn.com/l/mhxlJzf6MR",
        "https://aka.doubaocdn.com/l/rNsD2p4h9q",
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
for cls in TARGETS:
    for p in (DATA / cls).iterdir():
        if p.is_file():
            existing[hashlib.md5(p.read_bytes()).hexdigest()] = p.name

print(f"已有图片哈希: {len(existing)} 个\n")

for cls, urls in TARGETS.items():
    folder = DATA / cls
    idx = max_index(folder)
    start = idx + 1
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
            print(f"  [不是有效图片] {u}")
            continue

        idx += 1
        final = folder / f"{cls}_{idx:02d}.jpg"
        tmp.rename(final)
        existing[h] = final.name
        ok += 1

    print(f"{cls}: 新增 {ok} 张（{start} -> {idx}），重复 {dup}，失败 {bad}\n")

print("=" * 40)
total = 0
for cls in ("shooting", "dribbling", "layup"):
    n = sum(1 for p in (DATA / cls).iterdir() if p.is_file())
    total += n
    print(f"{cls:10s} {n:3d} 张")
print(f"{'合计':10s} {total:3d} 张")

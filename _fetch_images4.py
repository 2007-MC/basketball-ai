import urllib.request, hashlib
from pathlib import Path
from PIL import Image

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")
DATA = BASE / "data"

URLS = [
    "https://aka.doubaocdn.com/l/ByEvscebs3",
    "https://aka.doubaocdn.com/l/2yZL7Hwy5w",
    "https://aka.doubaocdn.com/l/YHZGO6bbnG",
    "https://aka.doubaocdn.com/l/TnMbMflJWe",
    "https://aka.doubaocdn.com/l/E6oDh98sT8",
    "https://aka.doubaocdn.com/l/m7sFp6CgXK",
    "https://aka.doubaocdn.com/l/RasR5gPIEM",
    "https://aka.doubaocdn.com/l/L3YijRz7Dc",
    "https://aka.doubaocdn.com/l/zVAUBBraGp",
    "https://aka.doubaocdn.com/l/Wq7VS8AKgb",
    "https://aka.doubaocdn.com/l/niafT9ohB3",
    "https://aka.doubaocdn.com/l/IpXJclqEwo",
    "https://aka.doubaocdn.com/l/8ZM3I9Vonk",
    "https://aka.doubaocdn.com/l/ukNCmjMmZ1",
    "https://aka.doubaocdn.com/l/5xjkBGKFpd",
    "https://aka.doubaocdn.com/l/xrpiwjBYdv",
    "https://aka.doubaocdn.com/l/c3LVY5TIMU",
    "https://aka.doubaocdn.com/l/RFHw7hQnds",
    "https://aka.doubaocdn.com/l/0KpmbfgENU",
    "https://aka.doubaocdn.com/l/iCo5V0VThb",
    "https://aka.doubaocdn.com/l/1ZHhol2Hnm",
    "https://aka.doubaocdn.com/l/zkx2GSgpxU",
    "https://aka.doubaocdn.com/l/goEvCGggHm",
    "https://aka.doubaocdn.com/l/4UjgUa6UZz",
    "https://aka.doubaocdn.com/l/8pmEQixQNv",
    "https://aka.doubaocdn.com/l/yNjuGse7lV",
]

folder = DATA / "shooting"


def max_index(f):
    m = 0
    for p in f.iterdir():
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

idx = max_index(folder)
print(f"起始编号: shooting_{idx+1:02d}\n")

ok = dup = bad = 0
for u in URLS:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
    except Exception as e:
        bad += 1
        print("  [下载失败]", u, type(e).__name__)
        continue

    h = hashlib.md5(data).hexdigest()
    if h in existing:
        dup += 1
        continue

    tmp = folder / "__tmp.jpg"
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
    final = folder / f"shooting_{idx:02d}.jpg"
    tmp.replace(final)
    existing[h] = final.name
    ok += 1

print(f"\n新增 {ok} 张，重复 {dup}，失败 {bad}")
n = len([p for p in folder.iterdir() if p.is_file()])
print(f"shooting 现在共 {n} 张")

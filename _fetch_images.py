import urllib.request, hashlib, sys
from pathlib import Path
from PIL import Image

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")
DATA = BASE / "data"

TARGETS = {
    "shooting": [
        "https://aka.doubaocdn.com/l/rcDceZTSTZ",
        "https://aka.doubaocdn.com/l/jWiSd9xJeV",
        "https://aka.doubaocdn.com/l/c58TFvwirj",
        "https://aka.doubaocdn.com/l/XAcvN6SqD7",
        "https://aka.doubaocdn.com/l/HDGj40UYI2",
        "https://aka.doubaocdn.com/l/ETIvYucQvD",
        "https://aka.doubaocdn.com/l/sxJEhoGS5d",
        "https://aka.doubaocdn.com/l/dgRiKxtVxT",
        "https://aka.doubaocdn.com/l/6kANYLr5rZ",
        "https://aka.doubaocdn.com/l/MvNxzFVyIX",
        "https://aka.doubaocdn.com/l/JSKKsftp4L",
        "https://aka.doubaocdn.com/l/hKt5mMkH1w",
        "https://aka.doubaocdn.com/l/2UFiB2WDoc",
        "https://aka.doubaocdn.com/l/VybY3GazDA",
        "https://aka.doubaocdn.com/l/EUeho7kaFU",
        "https://aka.doubaocdn.com/l/eQWQUNJDMS",
        "https://aka.doubaocdn.com/l/ZjvgRdyN5V",
        "https://aka.doubaocdn.com/l/A84PlO9Bph",
        "https://aka.doubaocdn.com/l/86WUJ0QPFV",
        "https://aka.doubaocdn.com/l/uVHam8fxiz",
        "https://aka.doubaocdn.com/l/Qe9MlRhNDn",
        "https://aka.doubaocdn.com/l/Fecz3q5ckT",
        "https://aka.doubaocdn.com/l/HONNjdx2b2",
        "https://aka.doubaocdn.com/l/vrtMEqwj06",
        "https://aka.doubaocdn.com/l/tqvXcsSKe8",
        "https://aka.doubaocdn.com/l/Iaq2tZCAbP",
        "https://aka.doubaocdn.com/l/T5yaw5qbqX",
        "https://aka.doubaocdn.com/l/quubgOoQBO",
        "https://aka.doubaocdn.com/l/dY98VgROAA",
        "https://aka.doubaocdn.com/l/M8hsqykwaT",
    ],
    "dribbling": [
        "https://aka.doubaocdn.com/l/64wSl3IbFY",
        "https://aka.doubaocdn.com/l/Gyh1btqyYl",
        "https://aka.doubaocdn.com/l/NvyfzMrHjH",
        "https://aka.doubaocdn.com/l/5w36F1iH3Q",
        "https://aka.doubaocdn.com/l/nKqviLGSHn",
        "https://aka.doubaocdn.com/l/UNVLRBuVVn",
        "https://aka.doubaocdn.com/l/9zzh6ruhPj",
        "https://aka.doubaocdn.com/l/qOGtrwubAj",
        "https://aka.doubaocdn.com/l/Tv0HXjUZUk",
        "https://aka.doubaocdn.com/l/Yh3ONUqNrg",
        "https://aka.doubaocdn.com/l/q9b3YvyqUc",
        "https://aka.doubaocdn.com/l/2lySrqxiSz",
        "https://aka.doubaocdn.com/l/3nv6Q3l5aX",
        "https://aka.doubaocdn.com/l/NAhkoESpZD",
        "https://aka.doubaocdn.com/l/wDVxmunVOq",
        "https://aka.doubaocdn.com/l/qwAUgNgtpr",
        "https://aka.doubaocdn.com/l/kfokm5MsTr",
        "https://aka.doubaocdn.com/l/HYB94m3fIS",
        "https://aka.doubaocdn.com/l/aYaoqjRsrk",
        "https://aka.doubaocdn.com/l/LKaH7VSteV",
        "https://aka.doubaocdn.com/l/NCkF7umEaX",
        "https://aka.doubaocdn.com/l/QghC21BL3u",
        "https://aka.doubaocdn.com/l/Wb9jQBHVWt",
        "https://aka.doubaocdn.com/l/i3ySntScEi",
        "https://aka.doubaocdn.com/l/UfZmRLiuVb",
        "https://aka.doubaocdn.com/l/a5nb2HAfSu",
    ],
    "layup": [
        "https://aka.doubaocdn.com/l/NZej2ju8rM",
        "https://aka.doubaocdn.com/l/9nJmqIOASC",
        "https://aka.doubaocdn.com/l/Q5Vigc5WjM",
        "https://aka.doubaocdn.com/l/M0YKWUklXA",
        "https://aka.doubaocdn.com/l/rAYPDCQeW9",
        "https://aka.doubaocdn.com/l/iVLqfGKJLU",
        "https://aka.doubaocdn.com/l/ViRz6dVXff",
        "https://aka.doubaocdn.com/l/THvZiw7KdR",
        "https://aka.doubaocdn.com/l/pIHGPN8Td6",
        "https://aka.doubaocdn.com/l/Udwk7xCQv7",
        "https://aka.doubaocdn.com/l/SaAmsNP2Y0",
        "https://aka.doubaocdn.com/l/wAkBRaCyMu",
        "https://aka.doubaocdn.com/l/vYLZp9WVUb",
        "https://aka.doubaocdn.com/l/rDWgSVXMVZ",
        "https://aka.doubaocdn.com/l/Ur874lX5bn",
        "https://aka.doubaocdn.com/l/AVhQr9D0QV",
        "https://aka.doubaocdn.com/l/yZJODrwKZw",
        "https://aka.doubaocdn.com/l/l7LfcNHocd",
        "https://aka.doubaocdn.com/l/VjCKfwWz96",
        "https://aka.doubaocdn.com/l/ZdWGuV7xU7",
        "https://aka.doubaocdn.com/l/tLmwJ2KrSG",
        "https://aka.doubaocdn.com/l/pcWbJX9pmw",
        "https://aka.doubaocdn.com/l/uwnf2bhmaE",
        "https://aka.doubaocdn.com/l/vyDTNXr3j8",
        "https://aka.doubaocdn.com/l/SBFIYlAMy3",
        "https://aka.doubaocdn.com/l/F30qpVzrbu",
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

summary = []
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

    summary.append((cls, start, idx, ok, dup, bad))
    print(f"{cls}: 新增 {ok} 张（{start} -> {idx}），重复 {dup}，失败 {bad}\n")

print("=" * 40)
total = 0
for cls in TARGETS:
    n = sum(1 for p in (DATA / cls).iterdir() if p.is_file())
    total += n
    print(f"{cls:10s} {n:3d} 张")
print(f"{'合计':10s} {total:3d} 张")

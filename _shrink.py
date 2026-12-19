from pathlib import Path
from PIL import Image
import subprocess

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")

out = subprocess.run(
    ["git", "diff", "--name-only", "--diff-filter=A", "HEAD~1", "HEAD", "--", "data"],
    cwd=BASE, capture_output=True, text=True, encoding="utf-8"
)
files = [BASE / f.strip() for f in out.stdout.splitlines() if f.strip()]
print("待处理:", len(files))

before = after = 0
for p in files:
    before += p.stat().st_size
    with Image.open(p) as im:
        im = im.convert("RGB")
        w, h = im.size
        m = max(w, h)
        if m > 640:
            s = 640 / m
            im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        im.save(p, "JPEG", quality=82, optimize=True, progressive=True)
    after += p.stat().st_size

print(f"压缩前 {before/1024/1024:.2f} MB -> 压缩后 {after/1024/1024:.2f} MB")
print(f"平均 {after/len(files)/1024:.0f} KB/张")

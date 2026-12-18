from pathlib import Path
from urllib.parse import quote

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")
DATA = BASE / "data"
OUT = Path(r"C:\Users\hp\DoubaoWork\chats\2026-12-14\new-chat\篮球图片筛选_第二批.html")

GROUPS = [
    ("dribbling", 39, "运球 dribbling"),
    ("layup", 42, "上篮 layup"),
]

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; padding: 24px 20px 60px;
  background: #f4f5f7; color: #1f2328;
  font-family: -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
}
h1 { font-size: 22px; margin: 0 0 6px; }
.hint { font-size: 14px; color: #5c6470; margin: 0 0 26px; line-height: 1.7; }
.hint b { color: #c2410c; }
h2 {
  font-size: 17px; margin: 34px 0 14px;
  padding-left: 10px; border-left: 4px solid #2563eb;
}
.grid {
  display: grid; gap: 12px;
  grid-template-columns: repeat(auto-fill, minmax(168px, 1fr));
}
.card {
  background: #fff; border: 1px solid #e3e6ea; border-radius: 8px;
  overflow: hidden;
}
.card img {
  display: block; width: 100%; height: 150px;
  object-fit: cover; background: #eceef1;
}
.name {
  font-size: 11px; padding: 6px 8px; color: #4b5563;
  font-family: Consolas, monospace; word-break: break-all;
}
"""

parts = ["<!DOCTYPE html>", '<html lang="zh-CN">', "<head>", '<meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width, initial-scale=1">',
         "<title>篮球图片筛选 · 第二批</title>", f"<style>{CSS}</style>", "</head>", "<body>",
         "<h1>第二批新增图片筛选</h1>",
         '<p class="hint">只列这次新下的图，之前那批你看过了。<br>'
         '觉得不能用的，把<b>图片下面的文件名</b>发给我，一次发几个也行，我统一删掉。</p>']

grand = 0
for cls, from_idx, title in GROUPS:
    files = sorted(
        p for p in (DATA / cls).iterdir()
        if p.is_file() and p.suffix.lower() == ".jpg"
        and "_" in p.stem and p.stem.split("_")[-1].isdigit()
        and int(p.stem.split("_")[-1]) >= from_idx
    )
    grand += len(files)
    parts.append(f"<h2>{title} · 新增 {len(files)} 张</h2><div class='grid'>")
    for p in files:
        uri = "file:///" + quote(str(p).replace("\\", "/"))
        parts.append(
            f"<div class='card'><img src='{uri}' alt='{p.name}' loading='lazy'>"
            f"<div class='name'>{p.name}</div></div>"
        )
    parts.append("</div>")

totals = []
for cls in ("shooting", "dribbling", "layup"):
    n = sum(1 for p in (DATA / cls).iterdir() if p.is_file())
    totals.append(f"{cls} {n}")
parts.append(f"<p class='hint' style='margin-top:34px'>当前总数：{' / '.join(totals)}，"
             f"合计 {sum(int(t.split()[1]) for t in totals)} 张。本页新增 {grand} 张。</p>")
parts += ["</body>", "</html>"]

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(parts), encoding="utf-8")
print(f"已生成: {OUT}")
print(f"本页图片: {grand} 张")

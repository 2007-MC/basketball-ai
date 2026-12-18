from pathlib import Path
import html

BASE = Path(r"C:\Users\hp\Documents\basketball-ai")
OUT = Path(r"C:\Users\hp\DoubaoWork\chats\2026-12-14\new-chat") / "篮球图片筛选.html"

CLASSES = [("shooting", "投篮"), ("dribbling", "运球"), ("layup", "上篮")]

cards_html = []
total = 0
for cls, cn in CLASSES:
    folder = BASE / "data" / cls
    files = sorted([p for p in folder.iterdir() if p.is_file()], key=lambda p: p.name)
    n = len(files)
    total += n
    cards_html.append(
        f'<div class="sec"><div class="sechead"><span class="cn">{cn}</span>'
        f'<span class="cls">{cls}</span><span class="cnt">{n} 张</span></div><div class="grid">'
    )
    for p in files:
        uri = p.as_uri()
        cards_html.append(
            f'<figure class="card"><img src="{uri}" loading="lazy" alt="{html.escape(p.name)}">'
            f'<figcaption>{html.escape(p.name)}</figcaption></figure>'
        )
    cards_html.append("</div></div>")

page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>篮球图片筛选 · 共 {total} 张</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0;}}
  body{{background:#faf8f3;color:#1b1a17;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:26px 22px 60px;}}
  h1{{font-size:22px;font-weight:800;letter-spacing:-.01em;margin-bottom:6px;}}
  .lede{{font-size:13.5px;color:#57534a;margin-bottom:8px;}}
  .tip{{font-size:13px;color:#c2410c;background:#fdf0e8;border-left:3px solid #c2410c;padding:10px 14px;margin:14px 0 28px;line-height:1.6;}}
  .sec{{margin-bottom:34px;}}
  .sechead{{display:flex;align-items:baseline;gap:12px;border-bottom:1.5px solid #1b1a17;padding-bottom:8px;margin-bottom:14px;}}
  .cn{{font-size:17px;font-weight:800;}}
  .cls{{font-family:Consolas,monospace;font-size:11.5px;color:#8a8378;}}
  .cnt{{margin-left:auto;font-family:Consolas,monospace;font-size:12px;color:#57534a;}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:10px;}}
  .card{{background:#fff;border:1px solid #ddd6c8;border-radius:2px;overflow:hidden;}}
  .card img{{width:100%;height:110px;object-fit:cover;display:block;background:#eee;}}
  .card figcaption{{font-family:Consolas,monospace;font-size:10.5px;color:#57534a;padding:5px 6px;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
</style>
</head>
<body>
<h1>篮球图片筛选</h1>
<p class="lede">三类共 {total} 张。图片按文件名排序，和 data 文件夹里的完全一致。</p>
<div class="tip">看的时候只做一件事：<b>找出不属于这一类、或者看不出在干什么的图</b>，记下文件名告诉我。<br>
标准很简单 —— 一眼看不出是投篮 / 运球 / 上篮的，就该删；背景乱、人太小、被遮住的，也可以删。</div>
{''.join(cards_html)}
</body>
</html>"""

OUT.write_text(page, encoding="utf-8")
print(f"已生成: {OUT}")
print(f"总数: {total}")
for cls, cn in CLASSES:
    print(f"  {cn} {cls}: {sum(1 for p in (BASE/'data'/cls).iterdir() if p.is_file())} 张")

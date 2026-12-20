# -*- coding: utf-8 -*-
"""给一张图预测篮球动作。规则和 app.py 完全一致。

用法：
    python predict.py 图片路径
"""

import sys
from pathlib import Path

import torch
from torchvision import transforms, models
from PIL import Image

ROOT = Path(__file__).parent
MODEL_PATH = ROOT / "model.pth"


class PadSquare:
    """把任意宽高比的图补成正方形（补灰边），内容一点不裁。"""

    def __init__(self, fill=(114, 114, 114)):
        self.fill = fill

    def __call__(self, img):
        w, h = img.size
        s = max(w, h)
        if w == h:
            return img
        canvas = Image.new("RGB", (s, s), self.fill)
        canvas.paste(img, ((s - w) // 2, (s - h) // 2))
        return canvas


# 视角一：和训练时完全一致（缩放 256 再居中裁 224）
view_narrow = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# 视角二：补成正方形后完整缩放，不裁任何内容
view_wide = transforms.Compose([
    PadSquare(),
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

CN = {"shooting": "投篮", "dribbling": "运球", "layup": "上篮"}


def main():
    if len(sys.argv) < 2:
        print("用法: python predict.py 图片路径")
        return
    img_path = Path(sys.argv[1])
    if not img_path.exists():
        print(f"找不到图片: {img_path}")
        return

    ckpt = torch.load(MODEL_PATH, map_location="cpu")
    classes = ckpt["classes"]

    # 用 torchvision 自带的模型定义，不走 torch.hub 去 GitHub 拉仓库（网不通会卡死）
    net = models.mobilenet_v3_small(weights=None)
    net.classifier[-1] = torch.nn.Linear(net.classifier[-1].in_features, len(classes))
    net.load_state_dict(ckpt["state_dict"])
    net.eval()

    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    ratio = w / h
    print(f"图片: {img_path.name}  尺寸 {w}x{h}  宽高比 {ratio:.2f}")

    with torch.no_grad():
        p_narrow = torch.softmax(net(view_narrow(img).unsqueeze(0)), dim=1)[0]
        # 规则和 app.py 一致
        if 0.65 <= ratio <= 1.9:
            probs = p_narrow
            rule = "单视角"
            p_wide = None
        elif ratio > 1.9:
            p_wide = torch.softmax(net(view_wide(img).unsqueeze(0)), dim=1)[0]
            probs = p_narrow * 0.2 + p_wide * 0.8
            rule = "极横图：完整视角占 80%"
        else:
            w, h = img.size
            ch = min(h, int(w / 0.75))
            y1 = max(0, (h - ch) // 2)
            pb = torch.softmax(
                net(view_narrow(img.crop((0, y1, w, y1 + ch))).unsqueeze(0)), dim=1)[0]
            probs = pb
            p_wide = None
            rule = "极竖图：裁掉上下空白后单视角"

    print(f"  走的规则: {rule}")
    for i, name in enumerate(classes):
        extra = "" if p_wide is None else f"   完整 {p_wide[i].item() * 100:5.1f}%"
        print(f"  {CN.get(name, name):4s} 窄 {p_narrow[i].item() * 100:5.1f}%{extra}"
              f"   最终 {probs[i].item() * 100:5.1f}%")

    best = probs.argmax().item()
    print(f"最终判断: {CN.get(classes[best], classes[best])}   {probs[best].item() * 100:.1f}%")


if __name__ == "__main__":
    main()

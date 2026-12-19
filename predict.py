# -*- coding: utf-8 -*-
"""给一张图预测篮球动作。两个视角各看一遍，取平均。

用法：
    python predict.py 图片路径
"""

import sys
from pathlib import Path

import torch
from torchvision import transforms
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


def main():
    if len(sys.argv) < 2:
        print("用法: python predict.py 图片路径")
        return
    img_path = Path(sys.argv[1])
    if not img_path.exists():
        print(f"找不到图片: {img_path}")
        return

    # 先从文件里读回类别名和权重
    ckpt = torch.load(MODEL_PATH, map_location="cpu")
    classes = ckpt["classes"]
    state = ckpt["state_dict"]

    # 建一个和训练时同结构的网络，把权重塞进去
    net = torch.hub.load("pytorch/vision", "mobilenet_v3_small", weights=None)
    net.classifier[-1] = torch.nn.Linear(net.classifier[-1].in_features, len(classes))
    net.load_state_dict(state)
    net.eval()

    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    ratio = w / h
    print(f"图片: {img_path.name}  尺寸 {w}x{h}  宽高比 {ratio:.2f}")

    # 横幅图被 CenterCrop 裁掉的越多，就越该信"完整视角"。
    # 宽高比 1.5 以上（明显是横图）给完整视角 0.8 的票权，方形图两边各半。
    w_wide = 0.8 if ratio > 1.5 else 0.5
    w_narrow = 1 - w_wide

    with torch.no_grad():
        p_narrow = torch.softmax(net(view_narrow(img).unsqueeze(0)), dim=1)[0]
        p_wide = torch.softmax(net(view_wide(img).unsqueeze(0)), dim=1)[0]
        probs = p_narrow * w_narrow + p_wide * w_wide

    print(f"  投票权重: 窄视角 {w_narrow:.0%} / 完整视角 {w_wide:.0%}")
    for name, p1, p2, pm in zip(classes, p_narrow, p_wide, probs):
        print(f"  {name:10s} 窄视角 {p1.item() * 100:5.1f}%   "
              f"完整视角 {p2.item() * 100:5.1f}%   加权 {pm.item() * 100:5.1f}%")

    best = probs.argmax().item()
    print(f"最终判断: {classes[best]}   {probs[best].item() * 100:.1f}%")


if __name__ == "__main__":
    main()

import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
from pathlib import Path
import gradio as gr

# 和训练脚本一样，用脚本自己所在的目录做基准
BASE = Path(__file__).resolve().parent

names = ["投篮", "运球", "上篮"]

# ── 1. 把网络结构重新搭一遍 ──────────────────────────────
# 加载 model.pth 时只存了"权重"（一堆数字），没有存结构。
# 所以必须先用同样的代码搭出骨架，再把数字灌进去。
# weights=None 表示不下载预训练权重——这里不需要，马上会被 model.pth 覆盖。
model = models.mobilenet_v3_small(weights=None)
model.classifier[3] = nn.Linear(model.classifier[3].in_features, 3)

# ── 2. 灌入训练好的权重 ─────────────────────────────────
ckpt = torch.load(BASE / "model.pth", map_location="cpu")
model.load_state_dict(ckpt["state_dict"])

# eval() 切到"推理模式"：关掉 dropout 之类只在训练时用的东西
model.eval()

# ── 3. 预处理：两个视角一起看 ──────────────────────────
# 视角 A（窄）：和训练时完全一致，缩放 256 再居中裁 224
tf_narrow = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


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


# 视角 B（完整）：补成正方形后整体缩放，篮筐和人物全都留在画面里
tf_wide = transforms.Compose([
    PadSquare(),
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def predict(img):
    if img is None:
        return None
    img = img.convert("RGB")
    w, h = img.size
    ratio = w / h

    # 手机横拍的图，窄视角会把左右各切掉三成，篮筐常常就在被切掉的位置。
    # 所以宽高比超过 1.5 就多信完整视角，方形图则两边各半。
    w_wide = 0.8 if ratio > 1.5 else 0.5
    w_narrow = 1 - w_wide

    # unsqueeze(0) 加一个"批次"维度：模型要的是 [N, 3, 224, 224]
    with torch.no_grad():
        p_narrow = torch.softmax(model(tf_narrow(img).unsqueeze(0)), dim=1)[0]
        p_wide = torch.softmax(model(tf_wide(img).unsqueeze(0)), dim=1)[0]
        prob = p_narrow * w_narrow + p_wide * w_wide

    return {names[i]: float(prob[i]) for i in range(3)}


demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="上传一张篮球照片"),
    outputs=gr.Label(num_top_classes=3, label="模型判断"),
    title="篮球动作识别",
    description="上传一张照片，判断是投篮、运球还是上篮。它只看单张静态图，动作越典型越准。",
)

if __name__ == "__main__":
    demo.launch()

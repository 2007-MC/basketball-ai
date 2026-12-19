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

# ── 3. 预处理 ───────────────────────────────────────────
# 必须和训练时测试集用的完全一致，否则模型看到的图和它学过的不是一回事
tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def predict(img):
    if img is None:
        return None
    img = img.convert("RGB")
    # unsqueeze(0) 加一个"批次"维度：模型要的是 [N, 3, 224, 224]，单张图只有 [3, 224, 224]
    x = tf(img).unsqueeze(0)
    with torch.no_grad():
        out = model(x)
        prob = torch.softmax(out, dim=1)[0]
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

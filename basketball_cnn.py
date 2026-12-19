import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms, models
from PIL import Image
from pathlib import Path
from sklearn.model_selection import train_test_split

classes = ["shooting", "dribbling", "layup"]
names = {0: "投篮", 1: "运球", 2: "上篮"}


class BallDataset(Dataset):
    def __init__(self, samples, transform):
        self.samples = samples
        self.transform = transform

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, i):
        path, label = self.samples[i]
        img = Image.open(path).convert("RGB")
        return self.transform(img), label


class PadSquare:
    """把任意宽高比的图补成正方形（补黑边），内容一点不裁。

    为什么必须有这一步：
    手机拍的横图宽高比经常到 2:1，直接 Resize+CenterCrop 会把左右各裁掉三成，
    而篮筐往往就在画面边缘——被裁掉之后，模型根本看不到"人和篮筐的距离"，
    只能靠人物姿势瞎猜。补成正方形再缩放，画面信息才是完整的。
    """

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


# 用脚本自己所在的目录做基准，避免"从哪个目录运行"导致找不到 data
BASE = Path(__file__).resolve().parent

# 收集所有样本
samples = []
for label, cls in enumerate(classes):
    for p in sorted((BASE / "data" / cls).glob("*")):
        if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            samples.append((p, label))
print("总样本:", len(samples))

# 训练时的图像增强
# 1) 随机裁一块再缩到 224：让模型见过"人不在画面正中"的各种位置
#    scale 从 0.7 提到 0.8，是因为新补的图是"人和篮筐同框"的广角，
#    裁太狠会把篮筐裁掉，模型就学不到"人和篮筐的距离"了
# 2) 随机左右翻转：左手上篮和右手上篮不该是两个类
# 3) 颜色抖动：不同球场地面从水泥灰到塑胶红差很多，别让模型靠地面颜色分类
# 训练时的图像增强：随机裁剪一块 + 翻转 + 颜色抖动
# 为什么用随机裁剪：238 张图太少，不裁就会死记硬背（试过去掉裁剪，训练集 93% 而测试集掉到 61%）。
# 随机裁能让模型每次看到不同的局部，逼它学通用特征，这是防过拟合的主力手段。
train_tf = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.05),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# 测试时只做缩放和居中裁剪，保持和训练时同样的尺度
test_tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# 预测时用的"第二视角"：把整张图补成正方形后完整缩放，一点不裁。
# 手机拍的横图宽高比能到 2:1，上面那套 CenterCrop 会把左右各切掉三成，
# 篮筐在画面边缘时就被切没了。补上这个视角，能让模型看到完整构图。
# 两个视角各出一次概率，最后取平均（见 predict.py）。
test_tf_wide = transforms.Compose([
    PadSquare(),
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

labels = [s[1] for s in samples]
idx = list(range(len(samples)))
train_idx, test_idx = train_test_split(
    idx, test_size=0.25, random_state=42, stratify=labels
)

train_ds = BallDataset([samples[i] for i in train_idx], train_tf)
test_ds = BallDataset([samples[i] for i in test_idx], test_tf)
print("训练:", len(train_ds), " 测试:", len(test_ds))

train_loader = DataLoader(train_ds, batch_size=8, shuffle=True)
test_loader = DataLoader(test_ds, batch_size=8)

# 加载在 ImageNet 上预训练好的 MobileNetV3
model = models.mobilenet_v3_small(
    weights=models.MobileNet_V3_Small_Weights.IMAGENET1K_V1
)

# 冻结原有参数：别人学好的眼睛不动
for p in model.parameters():
    p.requires_grad = False

# 只替换最后一层分类头，输出 3 个类别
in_features = model.classifier[3].in_features
model.classifier[3] = nn.Linear(in_features, 3)

criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.classifier[3].parameters(), lr=1e-3)

# 训练
for epoch in range(25):
    model.train()
    total = correct = 0
    loss_sum = 0.0
    for x, y in train_loader:
        optimizer.zero_grad()
        out = model(x)
        loss = criterion(out, y)
        loss.backward()
        optimizer.step()

        loss_sum += loss.item() * len(y)
        correct += (out.argmax(1) == y).sum().item()
        total += len(y)

    print(f"epoch {epoch + 1:2d}  训练准确率 {correct / total:.3f}  损失 {loss_sum / total:.3f}")

# 测试
model.eval()
correct = total = 0
records = []
with torch.no_grad():
    for x, y in test_loader:
        pred = model(x).argmax(1)
        for i in range(len(y)):
            records.append((y[i].item(), pred[i].item()))
        correct += (pred == y).sum().item()
        total += len(y)

print(f"\n测试准确率: {correct}/{total} = {correct / total:.3f}")
print("--- 逐张结果 ---")
for t, p in records:
    print(("对 " if t == p else "错 "), "真实:", names[t], " 模型猜:", names[p])

# 保存模型：把训练好的权重存到硬盘，下次直接读，不用再训 20 轮
save_path = BASE / "model.pth"
torch.save({"state_dict": model.state_dict(), "classes": classes}, save_path)
print(f"\n模型已保存: {save_path}")
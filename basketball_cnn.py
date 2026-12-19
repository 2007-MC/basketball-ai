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


# 用脚本自己所在的目录做基准，避免"从哪个目录运行"导致找不到 data
BASE = Path(__file__).resolve().parent

# 收集所有样本
samples = []
for label, cls in enumerate(classes):
    for p in sorted((BASE / "data" / cls).glob("*")):
        if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            samples.append((p, label))
print("总样本:", len(samples))

# 训练时的图像增强：随机裁一块、随机左右翻转
train_tf = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# 测试时只做缩放和居中裁剪，保持和训练一致
test_tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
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
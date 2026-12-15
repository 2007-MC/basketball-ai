from pathlib import Path
from PIL import Image
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# 三个类别，对应文件夹名
classes = ["shooting", "dribbling", "layup"]
names = {0: "投篮", 1: "运球", 2: "上篮"}

X = []   # 存图片数据
y = []   # 存标签

for label, cls in enumerate(classes):
    folder = Path("data") / cls
    for p in sorted(folder.glob("*")):
        if p.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        try:
            img = Image.open(p).convert("RGB")
            img = img.resize((64, 64))          # 统一压到 64x64
            X.append(np.array(img).flatten())   # 拉平成一串数字
            y.append(label)
        except Exception as e:
            print("跳过", p.name, e)

X = np.array(X)
y = np.array(y)
print("样本总数:", len(X), " 每张的像素特征数:", X.shape[1])
print("各类数量:", {names[k]: int((y == k).sum()) for k in range(3)})

# 分成训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)
print("训练:", len(X_train), " 测试:", len(X_test))

# 训练模型
model = LogisticRegression(max_iter=2000)
model.fit(X_train, y_train)

# 评估
pred = model.predict(X_test)
acc = accuracy_score(y_test, pred)
print("准确率:", round(acc, 3))
print("--- 每个样本的答案 ---")
for i in range(len(X_test)):
    mark = "对" if pred[i] == y_test[i] else "错"
    print(f"{mark}  真实: {names[y_test[i]]}  模型猜: {names[pred[i]]}")
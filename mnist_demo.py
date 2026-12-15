from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# 1. 加载数据：1797 张 8x8 的手写数字图片
digits = load_digits()
print("图片总数:", len(digits.images))
print("每张图大小:", digits.images[0].shape)
print("标签种类:", sorted(set(digits.target)))

# 2. 切成训练集和测试集，80% 用来学，20% 用来考
X_train, X_test, y_train, y_test = train_test_split(
    digits.data, digits.target, test_size=0.2, random_state=42
)
print("训练集:", len(X_train), "测试集:", len(X_test))

# 3. 建一个分类模型，让它从训练集里学规律
model = LogisticRegression(max_iter=5000)
model.fit(X_train, y_train)

# 4. 拿测试集考它，看猜对多少
pred = model.predict(X_test)
acc = accuracy_score(y_test, pred)
print("准确率:", round(acc, 4))

# 5. 抽 5 张，对比真实答案和模型答案
print("--- 抽查 ---")
for i in range(5):
    print("真实:", y_test[i], " 模型猜的:", pred[i])
from PIL import Image
from pathlib import Path

# 指向存放投篮照片的文件夹
folder = Path("data/shooting")

# 找出文件夹里所有 jpg 和 png 图片
images = list(folder.glob("*.jpg")) + list(folder.glob("*.png")) + list(folder.glob("*.jpeg"))

if not images:
    print("data/shooting 里还没有图片，先放一张篮球照片进去")
else:
    # 只拿第一张来试
    path = images[0]
    img = Image.open(path)

    print("文件名:", path.name)
    print("尺寸(宽, 高):", img.size)
    print("宽度:", img.size[0], "像素")
    print("高度:", img.size[1], "像素")
    print("颜色模式:", img.mode)
    print("像素总数:", img.size[0] * img.size[1])
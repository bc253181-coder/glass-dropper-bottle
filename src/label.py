"""生成瓶身丝印贴图 build/label.png。
用法: python src/label.py --brand YOUR BRAND --name 精华液 --sub SERUM --size "30 mL"
字体默认用思源宋体/黑体（Noto SC，OFL 许可），可用 --serif / --sans 换成别的可变字体。"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont
a = argparse.ArgumentParser()
a.add_argument("--brand", nargs="+", default=["YOUR", "BRAND"], help="一到两行")
a.add_argument("--name", default="精华液")
a.add_argument("--sub", default="SERUM")
a.add_argument("--size", default="30 mL")
a.add_argument("--serif", default="C:/Windows/Fonts/NotoSerifSC-VF.ttf")
a.add_argument("--sans", default="C:/Windows/Fonts/NotoSansSC-VF.ttf")
a = a.parse_args()
W, H = 2230, 2050
im = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(im)

def font(path, size, weight):
    f = ImageFont.truetype(path, size)
    f.set_variation_by_axes([weight])
    return f

def line(text, y, path, size, weight, gap, limit=1560):
    f = font(path, size, weight)
    width = lambda: sum(d.textlength(c, font=f) for c in text) + gap * (len(text) - 1)
    while width() > limit:          # 名字太长就自动缩小，不会绕到瓶子侧面
        size -= 6
        f = font(path, size, weight)
    x = (W - width()) / 2
    for c in text:
        d.text((x, y), c, font=f, fill=255)
        x += d.textlength(c, font=f) + gap

rows = a.brand[:2]
for i, t in enumerate(rows):
    line(t, (250 if len(rows) == 2 else 480) + 310 * i, a.serif, 300, 600, 30)
d.rectangle((W / 2 - 90, 1010, W / 2 + 90, 1018), fill=255)
line(a.name, 1110, a.sans, 185, 550, 50)
line(a.sub, 1370, a.sans, 115, 600, 45)
line(a.size, 1690, a.sans, 115, 600, 14)
out = Image.new("RGBA", (W, H), (255, 255, 255, 0))
out.putalpha(im)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(root + "/build", exist_ok=True)
out.save(root + "/build/label.png")

# 玻璃滴管瓶：用代码做的 3D 产品展示

![玻璃滴管瓶正面渲染图](docs/img/front.webp)

**[打开展示页（可以拖动旋转）](https://bc253181-coder.github.io/glass-dropper-bottle/)** · [5 秒短片](docs/glass-dropper-bottle.mp4)

瓶子、液体、标签和灯光全部由 Python 生成，用 Blender 的 Cycles 渲染，没有用实拍照片或现成模型。瓶身文字可以换成你自己的品牌。

*A glass dropper bottle built entirely from Python in Blender (Cycles). Change the label text, render stills or a looping turntable, and reuse the drag-to-rotate web viewer in `docs/`.*

## 怎么用

需要 [Blender 4.2](https://www.blender.org/download/lts/4-2/)、Python 3（装 `pillow`）和支持 OptiX 的 NVIDIA 显卡。

```bash
# 1. 生成瓶身文字
python src/label.py --brand 你的 品牌 --name 护发精油 --sub "HAIR OIL" --size "30 mL"

# 2. 出图：front 正面、angle 俯视、open 开盖；加 --half 先出小图
blender -b -P src/scene.py -- front

# 3. 出 150 帧旋转短片，再合成 MP4
blender -b -P src/scene.py -- video
ffmpeg -framerate 30 -i build/frames/f_%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 16 -movflags +faststart bottle.mp4
```

RTX 4070 笔记本实测：单张 1600×2000 约半分钟，整段短片约 14 分钟。

字体默认读取 `C:/Windows/Fonts` 里的思源宋体和思源黑体可变字体。其他系统请下载 [Noto CJK](https://github.com/notofonts/noto-cjk)，用 `--serif` 和 `--sans` 指定路径。

## 文件

| 路径 | 内容 |
|---|---|
| `src/scene.py` | 建模、材质、灯光、相机和渲染 |
| `src/label.py` | 瓶身文字贴图 |
| `docs/` | 展示页，`spin.js` 是拖动旋转组件，不依赖任何库 |

想改液体颜色，找 `scene.py` 里的 `LQ=glass("serum", …)`；想改瓶形，改 `lathe("body", …)` 的轮廓点（单位是厘米）。

## 许可

- 代码：[MIT](LICENSE)
- 图片和短片：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)
- 网页字体：思源宋体、思源黑体的子集，[SIL OFL 1.1](docs/fonts/OFL.txt)

瓶子和品牌都是虚构的样品。代码由 Claude 协助编写。

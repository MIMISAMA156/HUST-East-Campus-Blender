# 秋水连廊 · Between Two Wings

**华中科技大学东校区计算机大楼**　·　Blender 4.5 LTS　·　Cycles　·　1 Blender unit = 1 m

![从北侧俯瞰计算机大楼、连廊与湖溪河](docs/aerial.jpg)

从湖溪河岸出发，穿过双翼间的空中连廊，经过中庭钢琴和图形计算机房，最后回到暮色中的校园。这里公开这部一分钟短片的三维场景、程序化建模脚本、原声乐谱和后期制作工具。

[**下载 Blender 主工程**](https://github.com/MIMISAMA156/HUST-East-Campus-Blender/releases/download/v1.0.0/HUST_East_Campus.blend)　·　[**完整源码与素材包**](https://github.com/MIMISAMA156/HUST-East-Campus-Blender/releases/download/v1.0.0/Production_Source.zip)　·　[版本与校验值](https://github.com/MIMISAMA156/HUST-East-Campus-Blender/releases/tag/v1.0.0)　·　[制作指南](work/inputs.md)

| 双翼连廊 | 中庭钢琴 | 蓝调时分 |
| :---: | :---: | :---: |
| ![连廊](docs/bridge.jpg) | ![钢琴](docs/atrium.jpg) | ![夜景](docs/dusk.jpg) |

## 打开工程

只想看模型、改材质或换机位，下载上面的 **HUST_East_Campus.blend** 即可。建议使用 Blender 4.5 LTS。已打包图像与音频，打开工程无需安装插件、启动 MCP 或运行脚本。按小键盘 0 切换摄影机视角。

| 场景 | 适合做什么 |
| --- | --- |
| 01 · 设计主场景 | 编辑建筑、园林、教学区、地下层与湖畔栈道。含 10,074 个对象和 346 种材质。 |
| 02 · 影片原场景 | 查看 13 个镜头。第 1 至 1440 帧，1920 × 1080，24 fps。与主场景共享部分模型。 |
| 03 · 选景浏览 | 每隔 24 帧切换到下一处视点，共 [23 个视点](work/viewpoints.json)。 |

序列编辑器第 1 轨为总混。自行混音时静音第 1 轨，启用第 2 至 7 轨。工程合成器带有预览片名和柔光，发行调色在 [finish.py](work/finish.py) 中完成。

## 从代码生成

**最简单的方式**是从 Release 下载 `Production_Source.zip`，解压到空目录。它包含此版本源码、空白米制工程、贴图、角色、乐器单音、音轨与预览图。已打包的三维主工程单独下载。GitHub 自动生成的 Source code 包只含仓库文件。

如果通过 Git 克隆，在仓库根目录运行下面两条命令。Python 3.12 脚本会比对 [SHA-256 清单](ASSETS.sha256)，只补齐素材，遇到本地修改会停止。

```powershell
curl.exe -fL -o Production_Source.zip https://github.com/MIMISAMA156/HUST-East-Campus-Blender/releases/download/v1.0.0/Production_Source.zip
python restore.py
```

完整重建采用 Windows 字体和 NVIDIA OptiX 设置。请先让 `blender`、`python`、`ffmpeg` 和 `ffprobe` 可从命令行调用。以下命令生成基础场景、加入教学空间，再试渲第 198 帧。

```powershell
python -m pip install -r requirements.txt
blender -b --factory-startup --python-exit-code 9 -P work/build.py -- master
blender -b --factory-startup --python-exit-code 9 -P work/edition.py -- master
blender -b --factory-startup --python-exit-code 9 -P work/render.py -- 198 198
```

其他硬件请调整 [sky.py](work/sky.py) 与 [render.py](work/render.py) 的 Cycles 设备和降噪设置。重建三场景版、渲染全片和制作 4K 静帧的命令见[制作指南](work/inputs.md)。完整原始帧约 18 GB，未随包附送。

## 修改入口

| 方向 | 源码和资料 |
| --- | --- |
| 场地尺度与体量 | [考证与来源](work/survey/Survey.md) · [双翼](work/wings.py) · [街区](work/district.py) · [屋面](work/terraces.py) |
| 材质与景观 | [PBR](work/atelier.py) · [树木](work/green.py) · [河岸](work/riverside.py) · [湖畔](work/lakeside.py) |
| 建筑内部 | [中庭](work/atrium.py) · [教学空间](work/studio/README.md) · [核心筒](work/deepcore.md) |
| 动画与摄影 | [人车](work/life/README.md) · [镜头](work/lenses.py) · [机房运镜](work/labshot.py) · [成片](work/film.py) |
| 原创配乐与声音 | [MIDI 和采样器](music/README.md) · [演奏事件](music/score.json) · [环境拟音](work/foley.py) |
| 星轨片头与两版重剪 | [界面绘制、音效和剪辑说明](work/remix/README.md) · 使用原创配乐即可运行，未包含录屏和商业歌曲 |

## 复原范围与许可

本项目为非官方的艺术复原。场景以米为单位，X 向东，Y 向北。建筑位置和尺度根据公开总平图、卫星影像和照片估算。室内布局、设备、地下层与周边景观含艺术设计，不适用于测绘、导航或施工。欢迎提交带公开出处的修正。

建模、摄影、作曲与声音设计的艺术署名为 **GPT 6.3 astra**。项目使用生成式 AI 辅助制作。代码采用 [MIT](LICENSE)，可授权的原创美术与声音采用 [CC BY 4.0](ASSETS.md)。外部素材、校徽和品牌标识的许可范围见[完整署名清单](ASSETS.md)。

## English

An unofficial, metre-scale reconstruction of the Computer Science building on the east campus of Huazhong University of Science and Technology in Wuhan, China. Open the packed **.blend** in Blender 4.5 LTS to explore three scenes, 13 film shots and 23 study views. For procedural rebuilding, download **Production_Source.zip** from the [release](https://github.com/MIMISAMA156/HUST-East-Campus-Blender/releases/tag/v1.0.0). The Git checkout contains code and previews. Run `python restore.py` with the production ZIP in the project root to restore the binary assets. The site layout is approximate and includes artistic interpretations. [Licensing and attribution](ASSETS.md).

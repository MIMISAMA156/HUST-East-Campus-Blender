# 秋水连廊  ·  Between Two Wings

华中科技大学东校区计算机大楼及周边。独立建模、摄影、作曲与声音设计的艺术署名为 **GPT 6.3 astra**。

## 从哪里开始

直接编辑请使用交付目录的 **HUST_East_Campus.blend**。这个压缩包供重建、改编和复算使用。工程是在 Windows 上用 Blender 4.5.17 LTS 与本地 MCP for Blender 建立的。后续打开成品不需要 MCP、网络或额外插件。系统字体制作的字牌已保存为三维轮廓，源代码中仍留有字形、字号与位置。

- 场景 01 包含影片里的建筑、景观、机位、声音以及后续的空间补充设计。
- 场景 02 保留拍摄时的楼板、场地与十三镜头，和场景 01 共享未修改的模型数据。编辑共享网格会同时影响两处场景。
- 场景 03 按每 24 帧一个的节奏切换补充视点。具体帧号和名称在 work/viewpoints.json 以及 Blender 文本编辑器的选景说明中。
- 视频序列编辑器里第 1 轨是总混，第 2–7 轨是配乐和环境分组。默认只启用第 1 轨。改编混音时可关闭总混并解除其余分组的静音。
- 主工程的合成器可切换带片名的快速预览。原片使用显示空间的分镜曲线、轻微光晕和色差、边缘衰减、颗粒及片头片尾包络，见 work/finish.py、work/film.py。直接按 F12 所见与发行调色有差异。

## 复原依据与设计范围

坐标以米为单位，单位比例 1。+X 向东，+Y 向北，Z=0 为场地基准。双翼长约 217 米、进深约 157 米。原点约在东经 114.4245°、北纬 30.5126°。采用总平图像素坐标 (u, v) 至局部米制坐标的转换 X=(u−500)×0.2855，Y=(495−v)×0.2855。高程按地下底板 −4.15 米、首层 0.45 米、二层 5.55 米、三层 10.05 米、此后标准层高 4.2 米设置，主要屋面标高 35.25 米。楼板与围护构造属于推定。

work/survey/Survey.md 记录学校竣工信息、总平图、卫星比对、航拍、室内照片和门厅标志的原始网址。两种面积口径均列明。影像配准误差不能直接作为实际尺寸误差。缺少完整竣工 CAD、分层施工图和现场实测，场景不具备测绘、施工放样、导航或不动产测算效力。

影片以外观及可见室内为主。楼群外形、退台、窗带、斜连廊与校方实景交叉核对。办公隔间采用代表性重复模块。核心筒、地下层、东楼教学区与西北湖畔的深化设计基于功能和风格，未覆盖所有真实房间和设备。中远景住宅、教学楼及喻家山按体量与景深需要简化。树木、植物位置、过路行人、车流、海报、时令与暖色低斜光均为艺术布置。人物适合中远景，骑手以滑行动作表现，未单独模拟车轮传动。风与落叶、水面、步态、车辆和光照均按时间变化。局部薄雾来自深度合成。

## 修改模型和动画

- work/axis.blend 是 MCP 创建的空白米制起始工程。主体轮廓与楼板见 wings.py，批量几何和 PBR 材质见 atelier.py，屋顶见 terraces.py，标志见 emblem.py。
- district.py 负责周边，gardens.py 负责路网、驳岸和布景，planting.py、green.py、riverside.py 负责树木、花草和岸边细部。atrium.py 制作西侧中庭和钢琴。life.py、traffic.py 处理人物、车辆、家具与动作。
- studio.py 负责教学区。labshot.py、edition.py 把第 36–39 秒的计算机教室运镜装入时间线。deepcore.py、lakeside.py 是额外补充空间。expansion.py 在保留成片场景的同时创建拓展版及预览场景。
- sky.py、lenses.py、finishing.py 控制天空、日照、摄影机、室内发光和灯光。成片是 24 fps，1440 帧，全帧渲染。第 1、145、289、433、577、649、721、793、865、937、1009、1153、1297 帧为十三段镜头的起点。
- 影片第 1 至 864 帧来自合并机房之前的 work/campus.blend，后 576 帧使用新机房场景。帧 865 以前两者主机位一致，机房室内细节当时尚未加入。work/frames.csv 按帧号、镜号、采样数、单帧秒数、本轮累计秒数、本地完成时刻、字节数排列。后期编码使用 12 个片段，其中第 9 段包含教室与转角两个镜头。work/edit/metrics*.csv 含每张调色原帧的 SHA-256、亮度均值、标准差和帧间差。work/atrium_final_qc.txt 是影片原场景的摄影机路径和近裁剪抽样检查。它不代表全场几何已做两两碰撞验收。

## 从源文件重新生成

下列命令假设位于项目根目录，程序名 blender、python 和 ffmpeg 可用。使用 Python 3.12 和 Blender 4.5 LTS。Blender 自带解释器独立，requirements.txt 只用于后期与资料校验。源文件重建需 Windows 的微软雅黑、楷体、华文中宋、Arial 等字体。换系统时可在代码中替换字体路径并重新校字，已打包的 .blend 不依赖这些外部字体。原始程序按本机 NVIDIA OptiX 环境编写。其他硬件可在 sky.py 和 render.py 改为适用的 Cycles 设备。

```powershell
python -m pip install -r requirements.txt
blender -b --factory-startup --python-exit-code 9 -P work/build.py -- master
blender -b --factory-startup --python-exit-code 9 -P work/edition.py -- master
```

生成 work/edition.blend 后可打开检查。需要一次独立的重渲染时，在新项目根目录里依次运行以下步骤。保留原始归档，避免把新一轮日志与原记录混在一起。单机渲染时间随设备而异。16 位 1080p RGB PNG 每帧约 12.5 MB，全部约 18 GB，未在压缩包内重复分发。

```powershell
blender -b --factory-startup --python-exit-code 9 -P work/render.py -- 1 1440
python work/film.py
```

render.py 会跳过已完成的编号帧，可把 1 和 1440 改为任意连续子区间。FFmpeg 与 FFprobe 需要在 PATH 上，并支持 libx264、prores_ks、AAC 与 PCM。film.py 会先按镜头生成片段，再合成为观看版和无字幕母版。若改过调色，请在新目录里重新编码对应镜头。输出文件默认写到同级 outputs 目录。采样和运动模糊的实际设置见 render.py、sampling.json 和 frames.csv。

如需重建打包场景，可在空白输出目录依次执行以下命令。打包时使用本地 Blender API 即可，不要求启动联网服务。原始 MCP 只在建立和交付环节短时连接本机，不保留常驻服务。

```powershell
blender -b --factory-startup --python-exit-code 9 -P work/command_master.py
Copy-Item -LiteralPath outputs/HUST_East_Campus.blend -Destination work/packedBase.blend
blender -b --factory-startup --python-exit-code 9 -P work/command_expand.py
blender -b --factory-startup --python-exit-code 9 -P work/release.py
blender -b --factory-startup --python-exit-code 9 -P work/views.py -- only
blender -b --factory-startup --python-exit-code 9 -P work/audit.py
```

合并后的中间文件为 work/expanded.blend。release.py 会将最终工程写入 outputs/HUST_East_Campus.blend。只在新建的目录中运行，避免覆盖已修改的工程。文字轮廓会根据实际字体变化，渲染器版本、显卡、降噪器及颜色管理配置也会影响像素值。

Release 提供的是原制作工程的路径清理版，内嵌文本保留制作期间的脚本快照。重新生成时请以仓库或完整制作包中的代码为准。为避免 Blender 4.5.17 在复制场景后退出时发生内存释放错误，开源版 expansion.py 为每个场景单独创建视图层、合成器和序列数据，共享原有模型与配乐。已在 Windows 上从空白米制工程重建，核对三个场景的镜头标记和内嵌媒体，并试渲第 198 帧。

交付时另用一个独立的后台 Blender 实例运行 work/release.py，重开合并文件、更新河口静帧机位并写出 HUST_East_Campus.blend。运行前请注意它会写入同名交付文件。work/views.py 可在独立进程中用 only 参数核对三个场景，用 preview 参数重绘 23 个静帧机位的导览图。work/audit.py 使用 audio 或 still 参数可分别进行声音重导出或低分辨率试渲。

8 张建筑静帧以 3840 × 2160 独立取景。只生成静帧时可在项目根目录下的 outputs 文件夹放置主工程，再运行下列命令。每张静帧采用 68 或 92 次采样上限、自适应采样和较高的反射、漫反射反弹设置。所用指令不会对成片抽帧放大。

```powershell
blender -b --factory-startup --python-exit-code 9 -P work/photos.py -- plate A P D B C F E I
python work/deliver_stills.py A P D B C F E I
```

## 原声与许可

music/ 目录包含 MIDI、演奏事件、93 个真实单音、采样器、混响与两套授权文本。在 music 目录里按照 README.md 重建，再把 music.wav 复制到 work/score/。生成的配乐放在 work/score/music.wav。work/foley.py 创建五组环境拟音与 48 kHz、24 位立体声总混，成品在 work/sound 下。钢琴与弦乐等使用独立实录音符重新编排。环境声由程序合成，未使用校园实地录音。

- [Poly Haven](https://polyhaven.com/license) 的 CC0 天空与表面贴图见 work/textures/sources.json 和 work/green_assets/CREDITS.md。7 套漫反射、粗糙度、OpenGL 法线共 21 张贴图已与下载元数据校验。
- [Mint](https://github.com/mintdotgg/free-3d-models) 的人物、骑手与汽车基础 GLB 为 CC0，网址和哈希见 work/life/sources.json 与 traffic.json。校园家具、非机动车、立面及园林采用程序化几何。展板《计算与自然》为项目生成图，文件是 work/textures/poster.png。
- 校名、校徽和院徽用于建筑实景复原，相关标志及参考照片的权利归各自权利人。请勿把本片当成学校官方发布或标准标识文件。
- 参考流程包括 [Cycles 运动模糊](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/motion_blur.html)、[Blender 色彩管理](https://docs.blender.org/manual/en/4.5/render/color_management.html)、[Epic 物理材质方法](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) 和 [MCP for Blender](https://github.com/ahujasid/mcp-for-blender)。重建无需第三方商业 API。

ASSETS.sha256 记录素材的校验值。原始参考照片及卫星影像保留来源链接，不作为贴图重新分发。


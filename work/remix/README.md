# 星轨片头与两套重剪

这部分独立于 Blender 的 24 fps 原片时间线。它把 791 帧的模拟界面动画与 13 个重排镜头拼在一起，输出 1920 × 1080、48 fps。界面由代码绘制，不会登录任何服务。图中的模型名称和强度控件属于片头设计。

## 准备

先按[制作指南](../inputs.md)生成 `outputs/Between_Two_Wings_Clean_ProRes.mov`。它须为 1920 × 1080、24 fps、1440 帧，保留项目原始切点。安装根目录的 Python 依赖，确保可运行 Node.js、npm、FFmpeg 及 FFprobe。初始字体为 Arial Bold、Microsoft YaHei 和 Segoe UI。

从仓库根目录执行以下命令。

```powershell
cd work/remix
npm install
python title.py all
python prepare.py
node opening.cjs 1 4 15.51
node opening.cjs build
python mix.py
python edit.py fast long
```

- `title.py` 在 stars 生成 107 帧粒子序列。`prepare.py` 从第 6 秒提取北侧航拍作为展开画面。
- 用 `times.json` 调整输入文字、点击和预览时刻。修改提示词后同步更新 keys，每个汉字或标点对应一个时间。用 `node opening.cjs 1 4 15.51` 检查三个时刻的拼图，再用 build 生成 header.mp4。
- `mix.py` 默认使用素材包内的原创配乐，生成界面拟音、转场与两套剪辑点。原剪辑以约 0.59585 秒为一拍，默认示例音乐为 80 BPM，沿用画面的原剪辑点。要改变卡点请同时调整 beat、marks、总帧数与音乐的起点，保持切点严格递增。
- `python mix.py "D:\Audio\licensed.wav"` 可以改用自己有权使用的音轨。此模式按原剪辑的录音偏移设计，需要至少 70 秒音频，主重拍在输入的 24.513 秒，输出在第 791 帧后切入建筑。长版会在重复段寻找相似波形，短版在输入的 43.184 秒切出并留混响。换曲后需按实际节奏调整。
- `edit.py` 在各镜头内独立重采样 24 fps 画面，必要时混合相邻帧。输出保存在项目根目录的 outputs 下。fast 为 1739 帧，long 为 2880 帧。画面从预览推入航拍的时刻约为 16.48 秒。

原录屏、演唱录音及含该录音的成片不在本项目中。

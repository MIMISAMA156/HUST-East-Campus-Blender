# 秋水连廊 · Between Two Wings

电影配乐与声音设计署名 **GPT 6.3 astra**。这份工程只包含原创配乐，校园环境声、现场拟音和总混另存。每一个音符的开始时间、音高、力度、延音与编配均可编辑。

## 音乐与画面

全曲 20 小节，四四拍，速度每分钟 80 拍，共 60 秒。一拍 18 帧，一小节 72 帧，两小节 144 帧。演奏的微小自由速度会在每个六秒剪辑点归零。主旋律由 D、E、A、升 F 四音构成。结尾借用 G 小调的降 B，为湖岸的环境声留出余韵。

| 秒数 | 镜头与音乐 |
| --- | --- |
| 0–6 | 钢琴在开放的五度上提出主题，竖琴与弓弦逐渐浮现 |
| 6–12 | 单簧管从中音区回答钢琴，低音弦乐向下走 |
| 12–18 | 拨弦与短琶音构成三、三、二的八分音符节奏 |
| 18–24 | 长笛接过旋律，钟琴点亮高音 |
| 24–30 | 弦乐收束，挂留和弦移向室内 |
| 30–36 | 钢琴将主题下移一个八度，厅堂声缩短，听感贴近琴体 |
| 36–42 | 上行主题继续生长，单簧管反向回应 |
| 42–48 | 借用小调下属色彩，由竖琴和长笛引向再现 |
| 48–54 | 航拍段全体奏出主题，明亮但保留动态余量 |
| 54–60 | 大小调色彩交替，琴音在署名出现后自然衰减 |

## 直接使用

- Between_Two_Wings.mid 是标准 MIDI 1 型文件，分辨率每拍 960，含速度、拍号、调号、和弦标记及 11 条乐器轨。导入编曲软件可替换音色与编配。
- score.json 保存实际演奏的 434 个音符。t 和 duration 的单位为秒，n 为 MIDI 音高，v 为力度。可直接修改后重新运行 sampler.py。运行 composition.py 会根据手写乐谱重新生成 JSON 和 MIDI。
- mix.json 保存响度、峰值、各小节响度和分组总增益。纯配乐母带为 48 kHz、24 位、立体声 PCM WAV，2,880,000 个立体声采样帧，约 −19.10 LUFS，四倍过采样峰值约 −3.64 dBTP。实测左右声道相关系数约 0.688。
- 分组输出为带空间处理的 32 位浮点立体声 WAV。用相同的起点等增益叠加五组，再为总线乘以 mix.json 的 stem_master_linear_gain，可重建母带，误差仅为整型量化与抖动。

## 离线重建

解压后进入本目录。测试环境为 Python 3.12，依赖版本保存在 requirements.txt。音源已随工程提供，获取依赖后渲染不再需要网络。

```text
python -m pip install -r requirements.txt
python sampler.py --stems
python check.py
```

采样器会生成 music.wav、stems 下的五个乐器分组和混音统计。省略 --stems 仅输出总混和诊断信息。工程以固定随机种子生成演奏扰动与立体声厅堂响应。轻微的跨平台浮点差异可能影响最终校验值。开源版的资源清单见仓库根目录 ASSETS.sha256。fetch.py 可在音源遗失时按指定 Git 提交下载并验证原文件。

## 音源与授权

配乐使用 93 个独立录制的乐器单音。未使用现成歌曲、成套伴奏或商业配乐片段。

- [Meta Piano](https://github.com/facebookincubator/Meta-open-sound/tree/514c926efecdb3c7812bf00eedf8e5c8d61dd681/systems/instruments/meta-piano) 提供钢琴单音。原始授权文件为 bank/LICENSE_meta_0_0。
- [Versilian Studios Chamber Orchestra 2 Community Edition](https://versilian-studios.com/vsco-community/) 提供弦乐、拨弦、竖琴、长笛、单簧管和钟琴。使用[原始 WAV 版本](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)。原始授权文件为 bank/LICENSE_vsco_0_0。
- 两套单音的授权均为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。samples.json 逐项记录来源地址、Git 对象校验码、SHA-256 和许可。授权范围指原始单音。
- 再现处理中使用了音准校正、重采样、分层触键、运弓包络、声部定位、反向钢琴延音以及自行生成的双声道室内声学响应。不同音源采用的八度标记不同，sampler.py 已按频率校正。MIDI 回放由接收软件的软音源决定。


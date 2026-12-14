# 街道与流动人物模块

在 Blender 4.5.17 中运行。把 life.py 和同名 life 子目录并排放好，导入后调用 life.place(kind, (x, y, z), yaw=0, variant=0, scale=1.0, parent=None)。所有坐标以米计，角度为弧度，定位点落在地平面。场景内模型、材质、纹理和动作均为 Blender 数据，不依赖运行时脚本。摆放前可将 life.collection 设为现有目标集合。

- bike 与 scooter 各 8 个变体，朝 +X。bench 与 board 正面朝 −Y。bin 为分类桶，lamp 光臂朝 +X，bollard 为路桩。rack 与 shelter 沿 X 轴展开。life.parking((x,y,z), yaw=0, slots=8, covered=True, seed=0) 生成一个宽约 6.1 m、进深 2.4 m 的停车单元，最多 8 个车位。
- person 共 11 个静态变体。life.walk(a,b,start=1,end=1440,variant=0) 有 8 个可行走变体，会生成原生形态键与位置动画。三维路径端点为 a、b，建议按每秒 1.1 到 1.5 米布置。life.ride 同参数，表现自行车滑行。人物面部与骑行构造适于中远景，未做近距离骨骼、口型和车轮独立动力学。人行路径按地形选择，不自动避障。
- 车辆、车棚、家具、路灯和校园告示由本项目程序制作，海报内容为虚构校园活动。海报由 posters.py 离线生成，字体使用本机微软雅黑字库，仅打包栅格图像。
- 人物、骑手的基础几何与表面纹理由 Mint 的 CC0 1.0 公开 GLB 资产转换，逐项来源及原始文件 SHA-256 见 sources.json。来源目录 https://github.com/mintdotgg/free-3d-models 。授权说明 https://mint.gg/free-3d-models/collection/casual-people/realistic 。许可正文 https://creativecommons.org/publicdomain/zero/1.0/ 。比例、重定位、纹理采样、步态权重、形态键和路径为本项目设置。
- 重新生成时保留 life.py、life 目录里的 GLB、JPG、bin*.png、poster*.png 与来源记录。extract.py 可用 Pillow 和 NumPy 从 GLB 再提取纹理。

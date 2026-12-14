"""Offline shot index, sources and production handover."""
from pathlib import Path
import base64,json,io,sys,html,math,csv
from PIL import Image
W=Path(__file__).resolve().parent;out=W.parent/'outputs'
preview='--preview' in sys.argv
frames=[84,201,367,498,591,677,740,821,935,973,1097,1204,1370]
caps=['湖溪初照','两翼','校园漫游','穿行','红庭','序厅','共鸣','追光','光与几何','折翼','树影','远眺','灯火']
descriptions=['贴着水面向北移动，河岸的低枝、碎石和涟漪先入画。','从北向南俯瞰，退台、内院和斜连廊一起进入视野。','沿车棚横移，花坛、车篮和落叶依次掠过镜头。','沿中轴推向空中连廊，跟随向北行走的学生。','沿着石阶抬升，靠近铜红色门厅和学院浮雕。','从中庭一侧绕向三角钢琴，展现工作室和挑台。','镜头靠近琴键。弦乐退后，独奏在这里接过主题。','沿挑台逐层望向天窗，白色天光过渡到教室里的光与几何。','镜头沿计算机教室的桌排横移。屏幕上的曲面图形呼应刚刚掠过的天窗。','在东南角外侧绕行，让玻璃和挑檐勾出两翼的深度。','视线降到林下，穿过庭院中一排红枫和银杏。','从南侧上空回望主楼和街区，弦乐再次奏出主题。','暮色落下，窗光透出。镜头缓缓后退，留下树影和建筑。']
times=[0,6,12,18,24,27,30,33,36,39,42,48,54,60]
def still(f,w=640):
    p=W/'edit'/f'still{f:04d}.jpg'
    if not p.exists() and preview:p=W/'proof'/('col'+str([62,201,356,479,597,686,735,848,947,947,1090,1250,1350][frames.index(f) if f in frames else 1])+'.jpg')
    im=Image.open(p).convert('RGB')
    im.thumbnail((w,round(w*9/16)),Image.Resampling.LANCZOS)
    b=io.BytesIO();im.save(b,format='JPEG',quality=91,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
def clock(sec):return f'{sec//60:02d}:{sec%60:02d}'
data=json.loads((W/'verified.json').read_text('utf8'))
rows=list(csv.reader((W/'frames.csv').open(encoding='utf8')))
summ=[sorted(set(int(v[2]) for v in rows if int(v[1])==i)) for i in range(1,14)]
cards=''
for n,f in enumerate(frames):
    cards+=f"""<button class="shot" type="button" onclick="seekTo({times[n]})" aria-label="播放第 {n+1} 镜 {caps[n]}"><img alt="{caps[n]}" src="{still(f,690)}"><div class="row"><b>{caps[n]}</b><time>{clock(times[n])} – {clock(times[n+1])}</time></div><p>{descriptions[n]}</p><small>帧 {times[n]*24+1:04d}–{times[n+1]*24:04d}  &nbsp;·&nbsp;  {' / '.join(map(str,summ[n]))} spp</small></button>"""
def alink(url,title):return '<a target="_blank" rel="noreferrer" href="'+html.escape(url)+'">'+html.escape(title)+'</a>'
a=alink
sources=[
('建筑层数与外形','学校基建处的竣工航拍和地面暮景是形体主依据。地上 8 层、地下 1 层。'+a('https://jjc.hust.edu.cn/info/1097/2211.htm','基建处')+'公布 87,985 平方米，'+a('https://fdc.hust.edu.cn/info/1178/1751.htm','房管处')+'公布约 87,645.39 平方米。两个口径都保留，用来核查数量级。'),
('尺度与位置',a('https://www.sohu.com/a/508226682_121123706','规划公示转载')+'中的'+a('https://p1.itc.cn/q_70/images03/20211214/49ad90d390fb44c7ade5a6634aa1823b.png','总平图')+'按用地面积估算为 0.28523 米/像素。通过 '+a('https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9','Esri World Imagery')+' 影像比对 17 个近似同名点，得到 0.28596 米/像素。模型取 0.2855。影像投影、图纸与竣工差异仍会带来位置误差。'),
('门厅与室内',a('https://news.hust.edu.cn/info/1004/58779.htm','校友活动照片')+'提供门厅、中庭、钢琴和上层平台的参照。'+a('https://news.hust.edu.cn/images/logonew20240701.png','校徽轮廓')+'与院徽按建筑上的实际比例制作浅浮雕。室内陈设和未公开布局包含设计补全。'),
('街区关系',a('https://m.thepaper.cn/baijiahao_16499483','学校建设报道')+'和'+a('https://news.hust.edu.cn/info/1002/37251.htm','奠基资料')+'用于核对喻家湖东路、湖溪河、生态轴和空中联系。西侧住宅、南侧恩明楼和亮胜楼参照航拍，远景采用简化体量。'),
('材质与资产',a('https://polyhaven.com/license','Poly Haven')+' 提供 CC0 的天空、树皮、地面及粗糙度和法线贴图。人物、骑手与汽车基础模型取自 '+a('https://github.com/mintdotgg/free-3d-models','Mint CC0')+'。树形、草叶、校园家具和车棚由脚本生成。《计算与自然》是为本片生成的 AI 展板。'),
('原声与拟音','20 小节，80 BPM。钢琴、竖琴、弦乐和木管等由 434 个音符编排。音源来自 '+a('https://github.com/facebookincubator/Meta-open-sound','Meta Piano')+' 和 '+a('https://versilian-studios.com/vsco-community/','VSCO 2 CE')+' 的 93 个 CC0 单音。风、鸟、流水、车铃、脚步和室内混响由程序合成，未在校内录音。'),
('影像方法','渲染以 '+a('https://docs.blender.org/manual/en/4.5/render/color_management.html','AgX 色彩管理')+' 和 '+a('https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/motion_blur.html','物理运动模糊')+' 为基础。玻璃、铝板和铺装采用分离的反射、粗糙度和凹凸控制，可参看 '+a('https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine','Epic Games 材质指南')+'。大气透视由深度合成得到，镜头光晕和颗粒在调色阶段加入。'),
('本机制作','通过 '+a('https://github.com/ahujasid/mcp-for-blender','MCP for Blender')+' 建立米制工程并完成打包。后台 Blender 4.5.17 LTS 运行 Cycles 和 OptiX，逐帧保存 16 位 RGB PNG。H.264 版有片名与署名，ProRes 422 HQ 版保留干净的调色画面和 24 位音频。')]
head="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>秋水连廊 · 镜头与工程手册</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0e1719;color:#eef0ea;font-family:"Microsoft YaHei","PingFang SC",sans-serif;font-size:15px;line-height:1.85}main,header,footer{max-width:1340px;margin:0 auto;padding:0 5vw}header{padding-top:54px}h1,h2,b{font-family:"STZhongsong","Noto Serif SC",serif;letter-spacing:.065em;font-weight:400}h1{font-size:clamp(42px,6vw,82px);margin:0;line-height:1.3}h2{font-size:31px;margin:62px 0 19px}em,time,small,.kicker{font-family:Georgia,"Microsoft YaHei",serif;font-style:normal;color:#dfba87;font-variant-numeric:tabular-nums}.kicker{font-size:13px;letter-spacing:.27em;margin:0 0 18px}.meta{letter-spacing:.06em;color:#bbcdce;margin:12px 0 26px}video{display:block;width:100%;aspect-ratio:16/9;background:#071013}.row{display:flex;align-items:center;justify-content:space-between;gap:12px}.files{display:flex;gap:14px 26px;flex-wrap:wrap;padding:20px 0;border-bottom:1px solid #3a4645}a{color:#ebc696;text-decoration-color:#806948;text-underline-offset:4px}a:hover{color:white}.files a{font-size:14px}.grid{display:grid;gap:30px 24px;grid-template-columns:repeat(3,1fr)}button{font:inherit;text-align:left;background:transparent;padding:0;border:none;color:inherit;cursor:pointer}button img{display:block;width:100%;transition:filter .25s;aspect-ratio:16/9;object-fit:cover}button:hover img{filter:brightness(1.17)}button:hover b{color:#f1c687}button .row{padding:12px 0 0}b{font-size:21px}button p{font-size:14px;color:#bac6c7;margin:4px 0;min-height:54px}time,small{font-size:13px;letter-spacing:.035em}small{color:#98a9aa}.intro{max-width:56em;margin:2px 0 26px;color:#c5cfd0}section{padding:0 0 20px}dl{margin:0}dt{font-size:18px;color:#e4c297}dd{margin:0;color:#c6cfd1}.info{border-top:1px solid #344547;padding:19px 0;display:grid;gap:28px;grid-template-columns:180px 1fr}.paper{background:#e5e5db;color:#1f3337;margin-top:52px;padding:6px 0 54px}.paper h2{margin-top:42px}.paper .info{border-color:#bcc6bf}.paper dt,.paper dd{color:#254143}.paper dt{font-weight:600}.paper a{color:#6b4220}footer{padding:37px 5vw 69px;color:#95adae}footer strong{color:#efdfbf;font-family:Georgia;font-weight:400;font-size:24px}.mono{font-family:Consolas,monospace}.hint{font-size:13px;color:#93aaad} @media(max-width:930px){.grid{grid-template-columns:repeat(2,1fr)}.info{grid-template-columns:134px 1fr}}@media(max-width:610px){.grid,.info{grid-template-columns:1fr;gap:9px}.shot{padding-bottom:20px}button p{min-height:0}.kicker{font-size:11px}.row{flex-wrap:wrap}h2{font-size:26px}}
</style></head><body>"""
def infos(rows):return '<dl>'+''.join('<div class="info"><dt>'+n+'</dt><dd>'+d+'</dd></div>' for n,d in rows)+'</dl>'
doc=head+f"""<header><p class="kicker">BETWEEN TWO WINGS &nbsp; / &nbsp; A CAMPUS FILM</p><h1>秋水连廊</h1><div class="meta">华中科技大学东校区 · 计算机大楼 &nbsp; / &nbsp; 60 秒 &nbsp; / &nbsp; 1920 × 1080 · 24 fps</div></header>
<main><video id="movie" controls preload="metadata" playsinline poster="{still(201,1600)}" src="Between_Two_Wings.mp4"></video>
<nav class="files"><a href="Between_Two_Wings.mp4">播放影片</a><a href="HUST_East_Campus.blend" download>Blender 主工程</a><a href="Between_Two_Wings_Clean_ProRes.mov" download>无字幕母版</a><a href="Between_Two_Wings_OST.wav">原创配乐</a><a href="Production_Source.zip" download>制作源文件</a></nav>
<section><h2>十三个镜头</h2><p class="intro">点选画面可在上方跳转到对应镜头。离线使用时，将本页和 MP4 放在同一文件夹。</p><div class="grid">{cards}</div></section>
<section><h2>继续创作</h2>{infos([
('打开工程','用 Blender 4.5 LTS 打开主工程。无需运行脚本或连接网络。初始视图是北侧航拍，按小键盘 0 可退出摄影机。可在顶部场景菜单切换设计主场景、影片原场景和选景浏览。模型、材质、摄影机和声音都保存在工程内。'),
('单位与方向','1 个 Blender 单位等于 1 米，+X 向东，+Y 向北，+Z 向上。局部坐标原点约为东经 114.4245°、北纬 30.5126°。双翼包络约 217 × 157 米，屋面主要标高约 35.25 米。仅供视觉创作与空间推演，不作为测绘或工程依据。'),
('镜头与光线','13 个时间线标记绑定 13 台摄影机。移动到第 1、145、289、433、577、649、721、793、865、937、1009、1153、1297 帧可切换到各镜头起点。相机焦距、焦点、光照、窗光及曝光均可编辑。季节与时刻是艺术设计。'),
('声音与字幕','视频序列编辑器中第 1 轨为总混，第 2–7 轨为配乐和五组空间音效。要单独混音，先静音第 1 轨，再打开需要的分组。合成器内的“显示片名与柔光”用于预览。完整发行调色与字幕由制作包内的 finish.py、film.py 和 titles.py 生成。'),
('还原边界','主体外形、退台、连廊、门厅与中庭优先参考实景。层高、房间、立面背后和设备排布含设计推演。计算机教室为自主设计，地下层与西北湖岸深化供后续创作，远街区以体量为主。人物适合中远景，骑手使用滑行动作。摄影机路径和近裁剪做过检查，未逐对检验全场物体。'),
('工程统计',f"主工程含 {data['objects']:,} 个场景对象、{data['materials']} 种材质、{data['imagecount']} 份图像资源和 {len(data['sounds'])} 份声音资源。材质调节和模型重建的源文件均已归档。")])}</section></main>
<div class="paper"><main><h2>调研与制作依据</h2>{infos(sources)}</main></div>
<footer class="row"><span>独立建模 &nbsp; / &nbsp; 摄影 &nbsp; / &nbsp; 作曲 &nbsp; / &nbsp; 声音设计</span><strong>GPT 6.3 astra</strong></footer>
<script>const player = document.getElementById('movie');function seekTo(t){{player.currentTime=t;player.scrollIntoView({{behavior:"smooth",block:"center"}});player.play().catch(()=>{{}})}}</script></body></html>"""
def encoded_photo(src):
    return 'data:image/jpeg;base64,'+base64.b64encode(src.read_bytes()).decode('ascii')
if (W/'viewpoints.json').exists():
    points=json.loads((W/'viewpoints.json').read_text(encoding='utf8'))
    photos=''
    for i,v in enumerate(points):
        thumb=W/'portfolio'/f'view{i:02d}.jpg'
        if not thumb.exists() and preview:continue
        if not thumb.exists():raise FileNotFoundError(str(thumb))
        title=html.escape(v['name'].replace('|','·'))
        photos+=f'<button class="spot" type="button" onclick="showView(this)"><img loading="lazy" alt="{title}" src="{encoded_photo(thumb)}"><div><time>F{v["frame"]:03d}</time> &nbsp; {title}</div></button>'
    gallery=f"""<section><h2>主工程选景</h2><p class="intro">在 Blender 场景列表切换到「03 &nbsp; 选景浏览」，输入图下的帧号即可到达对应位置。每个视点保留 24 帧。这组小图用于定位，来自交付工程的快速试渲。教学区、地下层与西北湖岸包含自主设计。</p><div class="picks">{photos}</div>
    <dialog id="zoom"><img alt=""><p></p><form method="dialog"><button>关闭</button></form></dialog></section>"""
    doc=doc.replace('<section><h2>继续创作',gallery+'<section><h2>继续创作')
    doc=doc.replace('</style>','.picks{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:24px 18px}.spot div{padding-top:7px;font-size:13px}.spot time{font-family:Consolas,monospace}dialog{background:#142426;color:#efece4;border:none;padding:20px;width:min(88vw,880px)}dialog::backdrop{background:#071013cf}dialog img{display:block;width:100%}dialog p{margin-bottom:0}dialog button{color:#edc893} </style>')
    doc=doc.replace('<script>const player','<script>function showView(e){const w=document.getElementById("zoom");w.querySelector("img").src=e.querySelector("img").src;w.querySelector("p").textContent=e.innerText;w.showModal()}const player')
photographs=sorted((out/'4K').glob('*.jpg'))
if len(photographs)==8:
    grid=[]
    for src,name in zip(photographs,['北侧航拍','场地俯视','空中连廊','湖溪河岸','院名与台阶','中庭钢琴','暮色亮灯','南侧航拍']):
        im=Image.open(src);im.thumbnail((640,360),Image.Resampling.LANCZOS)
        buf=io.BytesIO();im.save(buf,format='JPEG',quality=89)
        thumb='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')
        grid.append(f'<a class="hires" target="_blank" href="4K/{src.name}"><img alt="{name}" src="{thumb}"><span>{name}　↗</span></a>')
    doc=doc.replace('<section><h2>主工程选景','<section><h2>建筑剧照</h2><p class="intro">从三维主工程单独渲染，分辨率 3840 × 2160。点击可查看原图。</p><div class="picks">'+''.join(grid)+'</div></section><section><h2>主工程选景')
    doc=doc.replace('</style>','.hires{display:block;color:#d7bf97;font-size:14px;text-decoration:none}.hires img{width:100%;display:block;margin-bottom:10px}.hires:hover{color:white}</style>')
path=(W/'review.html') if preview else (out/'制作手册.html')
path.write_text(doc,encoding='utf8')
print('GUIDE',len(doc),len(frames))




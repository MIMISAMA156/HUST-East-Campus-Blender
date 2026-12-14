const {createCanvas, Path2D, loadImage}=require('@napi-rs/canvas')
const fs=require('fs'),path=require('path'),{spawn}=require('child_process')
process.chdir(__dirname)
const k=require('./times.json'),W=1920,H=1080,fps=48
let canvas=createCanvas(W,H),g=canvas.getContext('2d')
let cover,txt="Microsoft YaHei",eng="Segoe UI",col="#fafafa",silver="#c6c7cb"
let t=0,n=0,cx,cy,scale,mx,my,cursor,curScale,alpha
const pi=Math.PI,abs=Math.abs,sin=Math.sin,cos=Math.cos,exp=Math.exp,clamp=v=>Math.min(1,Math.max(0,v)), sm=v=>{v=clamp(v);return v*v*(3-2*v)},S=(a,b,r=t)=>sm((r-a)/(b-a)),mix=(a,b,u)=>a*(1-u)+b*u,E=(a,b,r=t)=>{let v=clamp((r-a)/(b-a));return v*v*v*(v*(v*6-15)+10)}
function save(o=1){g.save();g.globalAlpha*=clamp(o)}
function back(){g.restore()}
function lines(pts,c,w=2){g.strokeStyle=c;g.lineWidth=w;g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke()}
function bubble(x,y,w,h,r,fill,brd,sw=1){g.beginPath();g.roundRect(x,y,w,h,r);if(fill){g.fillStyle=fill;g.fill()}if(brd){g.strokeStyle=brd;g.lineWidth=sw;g.stroke()}}
function disk(x,y,r,f,s,w=1){g.beginPath();g.arc(x,y,r,0,pi*2);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=w;g.stroke()}}
function segment(x,y,r,st,end,c,w=2.1){g.beginPath();g.arc(x,y,r,st,end);g.lineWidth=w;g.strokeStyle=c;g.stroke()}
function icon(data,col,thick=1.9,fill=false){let p=new Path2D(data);g.lineWidth=thick;if(fill){g.fillStyle=col;g.fill(p)}else{g.strokeStyle=col;g.stroke(p)}}
function shadow(c,amt,x=0,y=0){g.shadowColor=c;g.shadowBlur=amt*scale;g.shadowOffsetX=x*scale;g.shadowOffsetY=y*scale}
function light(x,y,r,c){let f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,c);f.addColorStop(1,'#00000000');disk(x,y,r,f)}
function word(s,x,y,size,color=col,w=400,align='left',font=txt){
 g.font=w+' '+size+'px '+font;g.textAlign=align;g.textBaseline='alphabetic';g.fillStyle=color
 g.fillText(s,x,y+size*(font===eng?.347:.354))
}
function english(s,x,y,size=25,c=col,w=400,align='left'){word(s,x,y,size,c,w,align,eng)}
function pivot(x,y,v){g.translate(x,y);g.scale(v,v);g.translate(-x,-y)}
function lightning(x,y,size,clr,fill=false){save();g.translate(x,y);g.scale(size,size);icon('M 2,-17 L -13,2 Q -14,4 -12,4 L -3,4 L -5,15 Q -5.4,18 -3,16 L 13,-3 Q 14.3,-5 12,-5 L 3,-5 L 5,-16 Q 5.3,-20 2,-17 Z',clr,2.35,fill);back()}
function mic(x,y){save();g.translate(x,y);bubble(-7,-16,14,24,7,null,col,2.6);segment(0,1,13,-.05,pi+.05,col,2.6);lines([[0,14],[0,19]],col,2.5);back()}
function check(x,y,c=col,r=1){save();g.translate(x,y);g.scale(r,r);lines([[-10,1],[-2.5,8.5],[11,-9]],c,2.6);back()}
function closeTo(x,y,r){return abs(x-mx)<r&&abs(y-my)<r}
const beam='M0,0 L0.6,29 Q0.7,31 2.4,29.9 L9.2,23.1 L15.1,35.9 Q16,37.6 17.8,36.7 L21.5,35.1 Q23,34.3 22.3,32.6 L16.1,20.2 L26.1,19.6 Q28.3,19.6 26.2,17.8 Z'
const xv=v=>906+498*v
function progress(){return S(k.drag,k.ultra)}
const names=['轻度','中等','高','Max','Ultra']
const clrs=['#e6e6e6','#cbdeff','#b7cffd','#c1c7ff','#a567ff']
const level=()=>Math.floor(progress()*4+.5)
const powername=()=>names[level()], powercolor=()=>clrs[level()]
const choice=()=>t>=k.model?'GPT-6.3 Astra':'GPT-6.2 Astra'
let seed=39
const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647}
const dust=Array.from({length:110},()=>[rand(),rand(),rand(),rand()])
function panel(x,y,w,h,r){
 save()
 shadow('#00000099',26,0,10)
 let f=g.createLinearGradient(x,y,x,y+h)
 f.addColorStop(0,'#232422');f.addColorStop(1,'#272827')
 bubble(x,y,w,h,r,f,'#454644',1.3);back()
}
function settings(){
 let drag=progress(),val=level(),fc=powercolor(),clicked=t>=k.fast
 let fade=S(k.pill,k.pill+.16)*(1-S(k.close,k.close+.133))
 let appear=1-S(k.menu,k.menu+.1)*(1-S(k.model+.111,k.model+.23))
 if(fade*appear<.001)return
 save(fade*appear)
 pivot(1300,933,.95+.05*fade);g.translate(0,18*(1-fade))
 panel(840,690,630,248,39)
 if(clicked){light(883,743,122,'#914eff42');light(1156,746,128,'#9756ff22')}
 if(closeTo(885,743,35)&&t<11.2)bubble(853,711,64,64,20,clicked?'#a872ff36':'#ffffff14')
 lightning(885,743,1,clicked?'#ae68ff':'#dddfe1',clicked)
 segment(1418,745,14,-2.36,2.48,'#bfc0c4',2.1)
 lines([[1405,729],[1405,740],[1416,740]],'#bfc0c4',2.1)
 save()
 if(val===4)shadow('#9051ff99',13)
 if(val<3)word(powername(),1155,745,32,fc,600,'center')
 else english(powername(),1155,743,35,fc,600,'center')
 back()
 if(t>6.72&&t<7.18&&mx>1040&&mx<1270&&abs(my-796)<25)bubble(1035,770,240,49,13,'#ffffff0c')
 english(choice(),1147,791,29,'#dedfe3',400,'center')
 lines([[1249,785],[1255,791],[1249,797]],'#c9cacf',2.1)
 bubble(872,847,566,58,29,'#424342')
 let thumb=xv(drag)
 if(drag>.0001){
  save()
  shadow('#6242e244',10)
  bubble(872,847,thumb-872+33,58,29,'#6168e9')
  back()
  save()
  bubble(872,847,thumb-872+33,58,29,null)
  g.clip()
  let fill=g.createLinearGradient(873,843,thumb+22,887)
  fill.addColorStop(0,'#3652e9'); fill.addColorStop(.48,'#5542d6');fill.addColorStop(1,'#8f54e9')
  g.fillStyle=fill;g.fillRect(871,845,573,64)
  let flow=g.createLinearGradient(875,0,1430,0)
  for(let i=0;i<33;i++){
   let a=i/32
   let wave=.5+.5*sin(a*6.2-4.2*(t-k.drag))
   let bloom=.41*exp(-(((a-1.65*(t-10.70))/0.32)**2))
   flow.addColorStop(a,'rgba(206,218,255,'+(.21*wave**3+bloom+.12*clicked)+')')
  }
  g.fillStyle=flow;g.fillRect(871,845,573,64)
  for(let [r,a,s,l] of dust){
   let x=872+566*((r+(t-k.drag)*(.026+.05*l))%1),y=847+58*a+sin(s*32+t*5)*4
   let v=.22+.65*(.5+.5*sin(l*31+4*t))
   disk(x,y,.72+1.81*s**4,'rgba(245,249,255,'+v+')')
   if(s>.96){lines([[x-4.1,y],[x+4.1,y]],'#ffffff77',.87);lines([[x,y-3.8],[x,y+3.8]],'#ffffff77',.87)}
  }
  back()
 }
 save()
 let active=S(8.79,8.88)*(1-S(10.36,10.53))
 shadow('#07071262',6,0,2)
 disk(thumb,876,34-active*1.5,'#fff')
 if(active)disk(thumb,876,39,null,'#ffffff33',2.4)
 back();back()
}
function menu(){
 let vis=S(k.menu,k.menu+.135)*(1-S(k.model+.117,k.model+.212))
 if(vis<.001)return
 save(vis)
 pivot(1228,923,.951+.049*vis);g.translate(0,18*(1-vis))
 let x=908,y=267,w=562
 panel(x,y,w,671,26)
 save()
 bubble(x+1,y+1,w-2,669,25,null);g.clip()
 light(1311,628,282,'#49757e1f')
 word('选择模型',x+26,303,24,'#b6b7b9',400)
 word('默认',x+26,349,28,'#f2f2f5',500)
 word('推荐模型集',x+26,384,23,'#a6a7aa')
 let items=['GPT-6.3 Astra','GPT-6.2 Sol','GPT-6.2 Astra','GPT-6.1 Terra','GPT-6.1 Sol','GPT-6 Astra','GPT-6 Sol','GPT-6 Luna','GPT-5.6 Luna']
 for(let i=0;i<items.length;i++){
  let yy=440+61*i,hov=abs(my-yy)<30.5&&mx>920&&mx<1450,sel=items[i]===choice()
  if(hov)bubble(x+10,yy-29,w-44,58,12,'#ffffff14')
  english(items[i],x+27,yy,29,hov?'white':'#efeff2',hov?500:400)
  if(sel)check(1407,yy,'#f8f8fb',1.15)
 }
 bubble(1451,290,12.5,588,6,'#696a69');icon('M 1450,281 L 1464,281 L 1457,274 Z M 1450,919 L 1464,919 L 1457,926 Z','#727371',1,true)
 back();back()
}


// Layout units are normalized to the reference viewport. Every zoom is drawn at output resolution.
const vf=1042, vh=vf*9/16, fzoom=.3595,barR=890.6,barY=534
const buttonX=x=>barR+(x-1470)*fzoom,buttonY=y=>barY+(y-990)*fzoom
const added=161/48, openAt=16.036, readyAt=15.277
k.film=13.125+added
const view={w:vf}
let rx,ry
function travel(a,b,x,y,z,fade=E){
 const s=fade(a,b)
 cx=mix(cx,x,s);cy=mix(cy,y,s);view.w=mix(view.w,z,s)
}
function camera(){
 cx=vf/2;cy=vh/2;view.w=vf
 travel(2.27,2.862,444,494,292)
 travel(2.8,4.134,482,496,354,S)
 travel(4.025,5.583,526,497,453,S)
 travel(5.47,6.119,637,498,716)
 travel(6.128,6.739,781,488,370)
 travel(6.91,7.414,791,413,562)
 travel(7.4,8.278,792,412,552,S)
 travel(8.277,8.858,778.5,488,376)
 travel(8.828,10.40,777,487,362,S)
 travel(10.423,11.204,774,485,369,S)
 travel(11.23,11.902,639,502,712)
 travel(11.91,12.29,642,504,699,S)
 travel(12.276,12.822,521,vh/2,1042)
 travel(12.889,13.48,641.5,271.2,711)
 travel(13.45,14.725,641.5,264.3,677,S)
 travel(14.73,15.277,641.5,270.4,710)
 travel(15.244,15.781,567.7,288.85,659)
 scale=W/view.w
}
function pointer(){
 let x=760,y=427
 const mv=(a,b,u,v,bend=0)=>{
  let s=S(a,b)
  x=mix(x,u,s);y=mix(y,v,s)+sin(pi*s)*bend
 }
 mv(2.109,2.533,342,488,-61)
 mv(5.2,5.59,734,422)
 mv(5.875,6.402,841,535,25)
 mv(6.55,6.912,buttonX(1190),buttonY(796),3)
 mv(7.08,7.946,buttonX(1125),buttonY(441),-6)
 mv(8.312,8.847,buttonX(906),buttonY(879),-32)
 if(t>k.drag){x=buttonX(xv(progress()));y=buttonY(879-3*sin(2*pi*progress()))}
 mv(10.407,10.802,buttonX(901),buttonY(748),-21)
 mv(10.995,11.302,buttonX(796),buttonY(729),-7)
 mv(11.369,12.166,942,532,25)
 mv(12.3,12.976,898,463,-2)
 mv(13.27,13.869,865,342,-9)
 mv(14.948,15.604,753,309,12)
 mv(15.543,16.001,455,415,26)
 rx=x;ry=y
 mx=1470+(x-barR)/fzoom;my=990+(y-barY)/fzoom
 cursor=(S(1.888,2.111)*(1-S(2.565,2.605))+S(5.717,5.94))*(1-S(12.32,12.517))+S(15.384,15.547)*(1-S(openAt+.03,openAt+.221))
 curScale=1
 for(let tm of [k.focus,k.pill,k.menu,k.model,k.drag,k.fast,k.close,k.send,openAt])curScale-=.194*exp(-(((t-tm)/.051)**2))
}
function mouse(){
 if(cursor<.001)return
 save(cursor)
 g.translate(rx,ry)
 for(let tm of [k.pill,k.menu,k.model,k.fast,k.send,openAt]){
  let d=(t-tm)/.185
  if(d>0&&d<1){save(.31*(1-d));disk(0,0,3+11*(1-(1-d)**2),null,'#f8f8ffff',.73);back()}
 }
 let z=curScale*(.376+1.25/(scale*35))
 g.scale(z,z)
 shadow('#00000099',1.51,.24,.75)
 if(t<3 && rx<392){
   lines([[0,-16],[0,16]],'#0e0e0f',4.5)
   lines([[0,-16],[0,16]],col,2.1);for(let i of [-16,16])lines([[-5,i],[5,i]],col,2.1)
 }else{
   g.rotate(-.186);icon(beam,'#090a0d',3.8);shadow('#00000000',0);icon(beam,'#fafbfc',1,true)
 }
 back()
}
function symbols(id,x,y,size=1,c='#d7d7d7'){
 save();g.translate(x,y);g.scale(size,size)
 const p=(d,w=1.12)=>icon(d,c,w),ln=(a,w=1.1)=>lines(a,c,w)
 if(id==='sidebar'){bubble(-5.9,-5.5,11.8,11,2.2,null,c,1.05);ln([[-1.2,-5.5],[-1.2,5.5]])}
 if(id==='back')ln([[2,-4.2],[-2,0],[2,4.2]],1.16)
 if(id==='next')ln([[-2,-4.2],[2,0],[-2,4.2]],1.16)
 if(id==='search'){disk(-.8,-.9,4.49,null,c,1.15);ln([[2.61,2.35],[6.45,6.05]],1.4)}
 if(id==='new')p('M .4,-5.6 H -3.1 Q -5.8,-5.6 -5.8,-2.9 V 3.1 Q -5.8,5.7 -3.1,5.7 H 3.2 Q 5.6,5.7 5.6,3.1 L 5.6,.2 M 4.15,-5.79 L -.95,-.6 L -1.6,1.9 L 1,-1e-1 L 6.15,-4.08 Q 6.9,-5.1 5.98,-5.86 Q 5.25,-6.69 4.15,-5.79 Z'.replace('1,-1e-1','1,1.2'))
 if(id==='dot'){
  p('M -6.5,0 Q -7,-3 -4,-3.93 Q -3.9,-7.15 -1,-6.3 Q 1,-8.27 3.01,-5.67 Q 6.54,-6 6.21,-2.9 Q 9,0 6.19,2.43 Q 6.83,5.88 3.27,5.87 Q 1.34,8.24 -.75,6.15 Q -4,7.03 -4.5,4 Q -7.72,3.7 -6.5,0 Z',1)
  disk(-1.95,-.95,.76,c); disk(1.95,-.95,.76,c)
 }
 if(id==='files'){bubble(-5.49,-3.63,9.04,9.42,1.82,null,c,1.15);p('M -2.14,-5.67 L 2.54,-6.53 Q 4.48,-6.7 4.93,-4.42 L 5.91,.43 Q 6.35,2.41 4.55,3.02 M -2.24,-3 L -.05,-.67 L 3.04,-.67')}
 if(id==='review'){
  for(let [a,b] of [[-4,-4.4],[-4,4.4],[4,4.4]])disk(a,b,1.4,null,c,1.11)
  p('M -4,-3 V 3 M -4,-1 Q -3,-3 0,-3 C 3.9,-3 4,-.7 4,3')
 }
 if(id==='plugins'){segment(0,0,6.29,.79,2*pi+.29,c,1.1);disk(-.42,0,2.91,null,c,1.05);p('M 2.41,-2.77 V 1.29 Q 2.99,4.02 5.96,1.93',1.1)}
 if(id==='more'){for(let a of [-3.47,3.47])for(let b of [-3.47,3.47])bubble(a-2.23,b-2.23,4.53,4.53,1.29,null,c,1.05)}
 if(id==='share')p('M -5.57,.27 V 3.82 Q -5.57,5.72 -3.52,5.72 H 3.52 Q 5.57,5.72 5.57,3.82 V .27 M 0,1.69 V -6 M -3.05,-2.88 L 0,-6 L 3.05,-2.88')
 if(id==='opts'){for(let yy of [-3.87,3.87]){disk(-4.14,yy,1.71,null,c,1.25);ln([[.43,yy],[6.4,yy]],1.2)}}
 if(id==='term'){bubble(-5.69,-5.69,11.38,11.38,2.36,null,c,1.08);p('M -2.96,-1.98 L -1,.13 L -2.96,2.08 M .39,2.08 H 2.88',1.08)}
 if(id==='open')p('M -4.14,4.14 L 4.14,-4.14 M -.8,-4.14 H 4.14 V .8',1.28)
 if(id==='expand')p('M -2,-5.2 H -5.2 V -2 M 2,-5.2 H 5.2 V -2 M -2,5.2 H -5.2 V 2 M 2,5.2 H 5.2 V 2',1.07)
 back()
}

const appbg='#10110f',edgebg='#0c0c0b',ink='#f4f4f4',hair='#292a28',ashen='#ababaa'
const leftX=232
function frame(){
 g.fillStyle=appbg;g.fillRect(-1300,-1500,4300,2800)
 const nav=S(k.send+.219,k.send+.519)
 g.fillStyle=edgebg;g.fillRect(-590,-999,822,2100);g.fillRect(-292,-500,2325,532)
 lines([[leftX,72.5],[1832,72.5]],hair,.83)
 lines([[leftX,36],[leftX,800]],'#20211f',.63)
 symbols('sidebar',18.43,16,.87,'#9c9e9d')
 symbols('back',48,16,.93,'#b2b2b2')
 symbols('next',79,16,.93,'#545453')
 for(let i=0;i<4;i++)word(['文件','编辑','视图','帮助'][i],104+i*45.73,16,12.83,'#acacab')
 lines([[962,17.5],[973.5,17.5]],'#999a99',.73);bubble(994,15.09,5.32,5.24,.01,null,'#acacac',.61)
 lines([[1022.2,15],[1026.3,19.3]],'#b6b6b6',.78);lines([[1022.2,19.3],[1026.3,15]],'#b6b6b6',.78)
 english('Codex',14.8,52.3,16.24,'#eeeeed',650)
 symbols('search',203.4,52.6,.9,'#939493')
 const menuItems=[['新聊天','new'],['dot','dot'],['资料空间','files'],['代码审查','review'],['插件','plugins'],['更多','more']]
 for(let i=0;i<menuItems.length;i++){
   let y=93.7+i*27.75
   symbols(menuItems[i][1],21.81,y,.866,'#dcdedb')
   if(i===1)english(menuItems[i][0],35.8,y,13.22,'#e6e6e5',500)
   else word(menuItems[i][0],35.8,y,12.79,'#e6e6e4')
 }
 bubble(226,145,4.6,108,2.2,'#181917')
 save(1-nav)
 word('新聊天',251.5,52.6,13.14,'#efefed',600)
 back()
 save(nav)
 word('还原华中科技大学新计算机大楼',251.5,52.6,13.05,ink,550)
 word('最近',16.8,273,11.63,'#929391')
 bubble(8,288,212,30,8,'#222321')
 word('还原东校区新计算机大楼',18.3,303,12.43,ink)
 if(t<15.588){
   for(let j=0;j<10;j++){
    let q=j*pi/5+6*t
    lines([[204+3.35*cos(q),303+3.35*sin(q)],[204+5.65*cos(q),303+5.65*sin(q)]],'rgba(190,199,205,'+(j*.092+.13)+')',1.01)
   }
 }
 back()
 symbols('share',1001,52.8,.875,ink);symbols('opts',1031,52.8,.923,ink)
 save(1-S(2.62,2.87))
 word('我们开始吧',638.6,286,21.56,'#f2f2f2',650,'center')
 back()
}
function compose(){
 const sent=S(k.send,k.send+.14)
 let s=S(k.pill-.04,k.pill+.104)*(1-S(k.close,k.close+.106)), num=k.keys.filter(v=>t>=v).length
 let highlight=(abs(ry-534)<13&&rx>=765&&rx<892&&t>5.58&&t<k.close)||t>=k.pill&&t<k.close
 const c=k.prompt.slice(0,num),waiting=t>k.send+.097&&t<15.724
 save()
 shadow('#00000032',5,0,1.3)
 bubble(321.55,466.48,640.65,87.51,18.96,'#2d2f2e','#3b3c3a',.79)
 back()
 if(!num||sent){
  save(!num?1:sent)
  word('和 Codex 一起工作',334.38,488.33,12.98,'#818381')
  back()
 }
 if(num&&sent<1){
  save((1-sent)*(1-.72*s))
  if(s>.02)g.filter='blur('+(1.9*s).toFixed(2)+'px)'
  word(c,334.38,488.56,13.23,'#f6f6f5')
  let reach=334.38+g.measureText(c).width
  if(num<30||(!s&&cos(7.77*(t-5.68))>-.23))
    bubble(reach+1,480.6,.85,16.21,.33,'#f9faf9')
  back()
 }else if(t>k.focus&&t<k.keys[0])bubble(333.9,480.6,.85,16.16,.3,col)
 lines([[336.4,barY],[345.75,barY]],ink,1.25);lines([[341.07,barY-4.73],[341.07,barY+4.74]],ink,1.25)
 word('完全访问',359.47,barY,11.77,'#d37536')
 let z=t>=k.fast, r=barR, w=z?132.7:114.5, left=r-w,up=powername()
 if(highlight||t<5.734||t>k.send+.152)bubble(left,521.75,w,24.57,12.28,highlight?'#414240':'#393a39')
 if(z)lightning(left+12.5,534,.286,'#ffffff',true)
 english(choice(),left+(z?21.22:8.15),barY,10.99,col,z?650:400)
 let co=level()===4?'#a85ffb':level()===0?'#dddfdd':powercolor()
 if(level()<3)word(up,r-25.52,barY,11.16,co,400,'center')
 else english(up,r-24.87,barY,11.02,co,z?600:450,'center')
 save()
 g.translate(910.5,533.4);g.scale(.373,.373);mic(0,0);back()
 let pressed=exp(-(((t-k.send)/.057)**2))
 save();pivot(942.7,534,1-.116*pressed)
 disk(942.7,534,12.59,waiting?'#eeeeed':!num||sent>.8?'#979896':abs(rx-943)<13.12&&abs(ry-534)<13.12?'#dadbda':'#fafbf9')
 if(!waiting){
   lines([[942.7,539.3],[942.7,528.9]],'#191a1a',1.16)
   lines([[938.13,533.52],[942.7,528.9],[947.27,533.52]],'#191a1a',1.16)
 }else bubble(938.55,529.8,8.36,8.36,1.79,'#181918')
 back()
}
function popups(){
 if(t<k.pill||t>k.close+.15)return
 save()
 g.translate(barR,barY);g.scale(fzoom,fzoom);g.translate(-1470,-990)
 let prev=scale
 scale*=fzoom
 settings();menu();scale=prev
 back()
}

// The original clip shows three dots, then a neutral shimmer through the status text.
function shimmer(s,x,y,start,sz=13.3){
 g.font='400 '+sz+'px '+txt
 const width=g.measureText(s).width
 const u=((t-start)/.946)%1
 const p=x-32+u*(width+62)
 const f=g.createLinearGradient(p-24,y,p+24,y)
 f.addColorStop(0,'#929392');f.addColorStop(.24,'#abaead');f.addColorStop(.49,'#f4f5f5');f.addColorStop(.73,'#bcbebb');f.addColorStop(1,'#929392')
 word(s,x,y,sz,f)
}
function taskline(start,y,text){
 let v=S(start,start+.137)
 if(v>.002){
  save(v)
  y+=3.7*(1-v)
  symbols('term',340.5,y,.956,'#898b89')
  word(text,356.4,y,12.6,'#a4a5a4')
  back()
 }
}
function conversation(){
 if(t<k.send)return
 let sent=S(k.send+.059,k.send+.298)
 let scroll=E(15.273,15.60)
 let x=334,y=111.8
 save()
 g.beginPath();g.rect(232.5,73,810,388.8);g.clip()
 g.translate(0,20-59*scroll)
 save(sent)
 g.font='400 13.46px '+txt
 let w=g.measureText(k.prompt).width+29.28
 let by=y+20.7*(1-sent)
 bubble(949-w,by-19.14,w,38.28,18.17,'#1c3459')
 word(k.prompt,949-w+14.61,by,13.46,'#f5f8ff')
 back()
 let dots=S(12.497,12.662)*(1-S(12.943,13.067))
 if(dots>.0001){
  save(dots)
  for(let i=0;i<3;i++){
   let b=.5+.5*cos((t-12.57-i*.11)*pi*2/.726)
   disk(x+3.18+i*7.64,166.2-.66*b,2.043,'rgba(240,242,242,'+(.175+.788*b)+')')
  }
  back()
 }
 let thinking=S(12.968,13.139)*(1-S(14.31,14.474))
 if(thinking>.0001){
  save(thinking);shimmer('正在思考',x,166.2+(1-thinking)*1.26,12.923,13.51);back()
 }
 let group=S(15.17,15.324)
 save(1-group)
 taskline(14.359,166.2,'已运行 Blender')
 taskline(14.79,194.53,'已运行 python film.py')
 let render=S(14.432,14.566)*(1-S(15.171,15.244))
 save(render)
 shimmer('正在生成视频预览',x,199+29*S(14.727,14.869),14.38,12.83)
 back();back()
 if(group>0){
  save(group)
  word('已运行 2 条命令',x,165.88,12.32,'#a2a39f')
  symbols('next',424.4,166.6,.627,'#8e9090')
  back()
 }
 const res='做好了，看看计算机大楼的秋天。'
 let len=Math.floor(clamp((t-15.19)/.294)*(res.length+1))
 if(len>0)word(res.slice(0,len),x,198,13.49,'#f6f7f5')
 back()
}
function preview(){
 if(t<15.315)return
 const u=S(15.315,15.52)
 const z=E(openAt+.01,k.film-.01)
 const ww=mix((425+22*u)*scale,W,z),hh=ww*9/16
 const tx=mix(960+(334-cx)*scale,0,z)
 const ty=mix(540+(241-59*E(15.273,15.60)+9*(1-u)-cy)*scale,0,z)
 const h=ww/447
 save(u)
 g.translate(tx,ty);g.scale(h,h)
 bubble(0,0,447,447*9/16,8.45*(1-z),'#222321')
 g.clip()
 g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'
 g.drawImage(cover,0,0,447,447*9/16)
 save(1-S(openAt,openAt+.14))
 const hover=(rx>344&&rx<538&&ry>396&&ry<435)
 let shade=g.createLinearGradient(0,140,0,252)
 shade.addColorStop(0,'#04090c00');shade.addColorStop(1,'#04090c44')
 g.fillStyle=shade;g.fillRect(0,140,447,112)
 let hot=exp(-(((t-openAt)/.061)**2))
 save()
 pivot(91,228,1-.06*hot)
 bubble(8.13,214,153.48,28,14,hover?'#161819f4':'#07090be1',hover?'#e6f3feaa':'#dadfe34a',.66)
 word('打开 秋水连廊.mp4',19.4,227.88,12.03,'#f8fafb',500)
 symbols('open',147.0,227.91,.84,'#f3f5f5')
 back()
 disk(426,20.5,11.5,'#07090cbf');symbols('expand',426,20.5,.84,'#f8fcff')
 back();back()
}
async function render(i){
 n=i;t=i/fps
 g.resetTransform();g.globalAlpha=1;g.lineCap='round';g.lineJoin='round'
 camera();pointer()
 let a=S(1.788,2.018)
 if(a>0){
  save()
  g.translate(960,540);g.scale(scale,scale);g.translate(-cx,-cy)
  frame();compose();popups();conversation()
  back()
  preview()
  save()
  g.translate(960,540);g.scale(scale,scale);g.translate(-cx,-cy)
  mouse();back()
 }
 if(a<1){
  save(1-a)
  const space=await loadImage(path.join(__dirname,'stars',('000'+i).slice(-3)+'.png'))
  g.drawImage(space,0,0,W,H)
  back()
 }
}

async function init(){
 cover=await loadImage('reveal.png')
 if(process.argv[2]!=='build'){
  const times=process.argv.length>2?process.argv.slice(2).map(Number):[2.16,2.74,3.86,4.65,5.86,6.79,7.48,8.22,8.83,9.48,10.38,10.95,11.99,12.45,12.75,12.95]
  let small=createCanvas(600,338),s=small.getContext('2d')
  let sheet=createCanvas(600*2,338*Math.ceil(times.length/2)),j=sheet.getContext('2d')
  for(let idx=0;idx<times.length;idx++){
   let f=times[idx]
   await render(Math.round(f*fps))
   if(times.length<=3)fs.writeFileSync('ui'+f+'.png',canvas.toBuffer('image/png'))
   s.imageSmoothingQuality='high';s.drawImage(canvas,0,0,600,338)
   j.drawImage(small,600*(idx%2),338*Math.floor(idx/2))
  }
  fs.writeFileSync('newcheck.jpg',sheet.toBuffer('image/jpeg',94))
  return
 }
 const args=['-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','48','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p','-c:v','libx264','-preset','fast','-crf','13','-tune','animation','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','48000','header.mp4']
 const ff=spawn('ffmpeg',args,{stdio:['pipe','inherit','inherit'],windowsHide:true})
 const complete=new Promise((r,j)=>ff.on('close',v=>v?j(v):r()))
 for(let i=0;i<fps*k.film;i++){
  await render(i)
  let b=Buffer.from(canvas.data())
  if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r))
  if(i%96===0)console.log('encoded',i,Date.now())
 }
 ff.stdin.end()
 await complete
 console.log('Intro ready')
}
init().catch(e=>{console.error(e);process.exit(1)})

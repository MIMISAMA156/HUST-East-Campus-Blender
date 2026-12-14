"""Self-authored bilingual campus diagrams and software displays."""
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi,sqrt,hypot
from pathlib import Path
import random,functools
R=Path(__file__).parent
random.seed(795)
@functools.lru_cache(None)
def font(size,style='b'):
    family={'b':'msyhbd.ttc','r':'msyh.ttc','l':'msyhl.ttc','k':'simkai.ttf','m':'CascadiaMono.ttf','h':'segoepr.ttf','n':'bahnschrift.ttf'}
    return ImageFont.truetype('C:/Windows/Fonts/'+family[style],size)
def new(w,h,bg):
    global im,d
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
def out(name):im.save(R/(name+'.png'),optimize=True)
def text(x,y,s,size,c,style='b',anchor='lt'):d.text((x,y),s,font=font(size,style),fill=c,anchor=anchor)
def poly(p,c,w=2):d.line(p,fill=c,width=w,joint='curve')
def line(x,y,a,b,c,w=2):poly([(x,y),(a,b)],c,w)
def rect(x,y,w,h,c,r=0):d.rounded_rectangle((x,y,x+w,y+h),r,fill=c)
def spot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def arrow(x,y,a,b,c,w=3):
    line(x,y,a,b,c,w)
    u=(a-x)/hypot(a-x,b-y);v=(b-y)/hypot(a-x,b-y)
    for s in [1,-1]:line(a,b,a-19*u+s*9*v,b-19*v-s*9*u,c,w)
def mesh(x,y,r,color,alt,weight=2):
    for j in range(16):
        v=pi*(j-7.5)/16;pts=[]
        for i in range(67):
            u=2*pi*i/66
            k=.75+.22*cos(3*u+2*v)
            pts.append((x+r*k*cos(v)*cos(u),y+r*(.65*k*cos(v)*sin(u)+.47*sin(v))))
        poly(pts,alt if j in (7,8) else color,weight+1 if j==8 else weight)
    for i in range(26):
        u=2*pi*i/26;pts=[]
        for j in range(16):
            v=pi*(j-7.5)/16;k=.75+.22*cos(3*u+2*v)
            pts.append((x+r*k*cos(v)*cos(u),y+r*(.65*k*cos(v)*sin(u)+.47*sin(v))))
        poly(pts,color,weight)
ink='#162B38'; cream='#EBE8DF'; blue='#172F46'; jade='#17433E'; mint='#7FDBCA'; amber='#E1A26D';rust='#AC4B35'
new(2200,900,'#142C3E')
for k in range(0,2200,62):line(k,0,k,900,'#1B374B',1)
for k in range(0,900,62):line(0,k,2200,k,'#1B374B',1)
text(103,74,'HUST    /    COMPUTER GRAPHICS',39,mint,'m')
text(102,238,'光与几何',143,'white')
text(112,430,'LIGHT AND GEOMETRY',60,cream,'n')
line(113,556,850,556,'#577887')
text(111,621,'计算机图形学    ·    实验课',40,cream,'r')
text(115,776,'SURFACE PARAMETERIZATION     /     04',28,amber,'m')
mesh(1602,466,536,mint,amber,3)
out('lecture')
code=['from math import sin, cos, pi','import numpy as np','','def surface(u, v):','    k = 0.75 + 0.22 * cos(3*u + 2*v)','    x = k * cos(v) * cos(u)','    y = k * cos(v) * sin(u)','    z = 0.47 * sin(v)','    return np.array([x, y, z])','','def sample(n, m):','    s = np.linspace(0, 2*pi, n)','    t = np.linspace(-pi/2, pi/2, m)','    return [surface(u,v) for u in s for v in t]','','points = sample(64, 32)','print(len(points))']
for j in range(4):
    new(1280,720,['#131D28','#18242E','#112425','#222735'][j])
    rect(0,0,1280,42,'#293745');text(25,10,'LAB     File     Edit     View     Selection     Run     Terminal',18,'#C2CED7','m')
    rect(0,42,62,650,'#202F3B')
    for k in range(8):
        d.rounded_rectangle((17,74+k*67,42,99+k*67),radius=5,outline='#ADBAC5' if k==0 else '#5E7182',width=3)
    text(86,59,'surface.py  ×      scene.py       notes.md',19,'#D3DCDA','m')
    rect(74,86,157,3,mint)
    for i,s in enumerate(code):
        y=112+25*i
        text(90,y,str(i+1),15,'#576675','m')
        if i==(5+j*3):rect(123,y-5,510,24,'#253E4E')
        text(132,y,s,16,('#EABB84' if s.startswith('def') else '#98D8E7' if i<3 else '#B2C6CC'),'m')
    rect(65,570,631,124,'#121A24');text(92,588,'TERMINAL    |    DIAGNOSTICS',17,'#CEDAD4','m');text(92,629,'$ python surface.py',16,mint,'m');text(92,660,'2048',16,'#A5B8C7','m')
    rect(697,57,566,625,'#101C25',9)
    for k in range(28):
        line(702+k*20,93,702+k*20,632,'#192C36',1)
        line(702,93+k*20,1255,93+k*20,'#192C36',1)
    text(720,73,'Preview     /     Wireframe',17,'#DAE3DC','m')
    mesh(971,335,252,[mint,amber,'#89AADA','#78B0B9'][j],cream,1)
    for k in range(4):
        rect(734,574+25*k,379,6,'#2E3F4B',3);rect(734,574+25*k,128+57*((j+k)%4),6,mint,3)
    rect(0,693,1280,28,['#416D86','#5F547F','#21615E','#7D553D'][j]);text(36,701,'main    ✓       0 warnings',14,'white','m');text(884,701,'UTF-8      Python      64 × 32',14,'white','m')
    out('display'+str(j))
new(2480,860,'#E0E4DC')
pen='#174579';red='#B94739';teal='#1D715F';black='#253345'
text(92,68,'最短路径问题',76,pen,'k')
text(116,190,'Dijkstra',60,black,'h');text(436,213,'w (u, v)  ≥  0',42,teal,'h')
poly([(84,156),(221,158),(433,154),(553,144)],red,4)
gray=[(152,516),(418,321),(451,694),(765,394),(815,686),(1061,514)]
for j,(a,b,w) in enumerate([(0,1,2),(0,2,5),(1,2,2),(1,3,4),(2,4,3),(3,4,1),(3,5,4),(4,5,2)]):
    x,y=gray[a];u,v=gray[b];c=red if j in (0,2,4,7) else pen
    line(x,y,u,v,c,8)
    text((x+u)/2+22,(y+v)/2-29,str(w),36,c,'h','mm')
for i,((x,y),cost) in enumerate(zip(gray,[0,2,4,6,7,9])):
    spot(x,y,58,black);spot(x,y,50,'#E0E4DC');text(x,y,'SABCDE'[i] if i<5 else 'T',44,black,'h','mm')
    text(x-73,y-75,str(cost),38,teal,'h','mm')
line(1193,84,1190,781,'#ACB8B9',3)
text(1286,72,'松弛操作',68,teal,'k');text(1639,76,'Relaxation',57,pen,'h')
text(1297,215,'if d [v] > d [u] + w (u, v)',52,black,'h')
text(1418,320,'d [v] = d [u] + w (u, v)',52,pen,'h')
text(1418,422,'prev [v] = u',52,pen,'h')
poly([(1331,564),(2271,569)],red,4)
text(1305,631,'S → A → B → D → T',58,red,'k')
text(1318,734,'2 + 2 + 3 + 2 = 9',42,black,'h')
out('whiteboard')
# Vinyl wayfinding and book-cover series.
for j,(latin,han,base) in enumerate([('COMPUTING LAB','图形计算实验室',blue),('READING ROOM','开放阅览室',jade),('SEMINAR ROOM','研讨教室',rust)]):
    new(860,490,base)
    text(51,45,'04',103,'white','n');text(183,61,' /  0'+str(1+j),81,amber,'n')
    line(48,185,806,185,'#B1BEBE',3)
    text(51,239,han,75,cream);text(51,386,latin,39,cream,'n')
    out('sign'+str(j))
    new(680,960,[cream,'#173C36','#7F3926'][j])
    h=[blue,'#CADFD0','#EED6BC'][j]
    text(45,40,'SCHOOL OF COMPUTER SCIENCE',23,h,'m');line(44,90,636,90,h,2)
    text(47,148,['图形计算','阅读与思考','算法设计'][j],72,h);text(47,249,['GEOMETRY','THE READING ROOM','ALGORITHMS'][j],31,h,'n')
    if j==0:mesh(342,584,315,blue,rust,2)
    elif j==1:
        for k in range(12):
            x=88+k*28;y=512-11*k;line(x,y,x+108,y+222,h,4);line(x+108,y+222,x+181,y+188,h,3);line(x,y,x+69,y-38,h,3)
    else:
        for k in range(19):
            a=2*pi*k/19;x=343+224*cos(a);y=583+224*sin(a)
            for b in [3,7]:line(x,y,343+224*cos(a+b),583+224*sin(a+b),h,2)
            spot(x,y,8,h)
    text(43,869,'0'+str(j+1)+'    /    HUST    ·    EAST CAMPUS',26,h,'m')
    out('print'+str(j))
new(1024,724,'#EEEDE6')
for i in range(2):
    x=64+500*i
    text(x,48,['光线与曲面','法向量计算'][i],40,ink)
    text(x,112,['LOCAL COORDINATES','SHADING MODEL'][i],18,rust,'m')
    for j in range(11):
        y=186+j*20
        for k in range(8):rect(x+48*k,y,random.randint(28,46),5,'#778287')
    if i==0:
        for j in range(15):poly([(x+t,530+58*sin(.017*t+.036*j)+j*4) for t in range(386)],blue,2)
    else:
        spot(x+195,550,92,'#BDCEC8')
        for k in range(12):line(x+195,550,x+195+93*cos(k*.523),550+93*sin(k*.523),ink,2)
        arrow(x+195,552,x+195,426,rust,5)
    text(x,677,'0'+str(7+i),14,ink,'m')
line(508,7,508,713,'#ACAEA5',4)
out('notes')
new(1900,460,'#C6B694')
rect(6,6,1888,448,'#184038')
text(55,46,'开放阅览室',173,cream);text(55,295,'READING ROOM     /     EAST WING',66,'#E1C28E','n')
for j in range(18):
    x=1378+j*12;y=122-j*1.1
    poly([(x,y),(x+31,y+214),(x+111,y+176)],amber,4)
out('reading')
# Mechanical keyboard cap atlas; each face receives its own UV cell.
labels=[
    ['Ctrl','◇','Alt','Fn',' ',' ',' ',' ',' ',' ',' ','Alt','Ctrl','←','↓','→','0','.','↵'],
    ['⇧','Z','X','C','V','B','N','M',',','.','/','⇧','','↑','','1','2','3','↵'],
    ['⇪','A','S','D','F','G','H','J','K','L',';',"'",'↵','','','4','5','6','+'],
    ['Tab','Q','W','E','R','T','Y','U','I','O','P','[',']','|','','7','8','9','+'],
    ['~','1','2','3','4','5','6','7','8','9','0','-','=','←','','/','*','-','Num'],
    ['Esc','F1','F2','F3','F4','F5','F6','F7','F8','F9','F10','F11','F12','Ins','Del','Prt','Pg','Up','Dn']]
new(19*64,6*64,'#172020')
for j,row in enumerate(labels):
    for k,s in enumerate(row):
        x=64*k;y=64*(5-j)
        rect(x+2,y+2,59,59,'#2B3132' if k%3 else '#282E2F',5)
        text(x+30,y+30,s,23 if len(s)>1 else 30,'#D9E1D9','n','mm')
out('caps')


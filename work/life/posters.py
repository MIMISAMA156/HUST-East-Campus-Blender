from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from math import pi, cos,sin
import random
root=Path(__file__).parent
def font(s,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',s)
def txt(x,y,msg,s,color,b=False):d.text((x,y),msg,font=font(s,b),fill=color,anchor='lt')
def rect(x,y,w,h,col):d.rectangle((x,y,x+w,y+h),fill=col)
def dots(x,y,w,h,col):d.ellipse((x,y,x+w,y+h),fill=col)
def line(pt,col,w=2):d.line(pt,fill=col,width=w)
for j in range(2):
    im=Image.new('RGB',(2048,900),'#DEDCD3');d=ImageDraw.Draw(im)
    R=random.Random(j)
    rect(0,0,2048,122,'#173553' if j==0 else '#2C534B')
    txt(44,34,'华中科技大学    /    计算机科学与技术学院',42,'white',True)
    txt(1410,38,'EAST CAMPUS     •     STUDENT LIFE',30,'#EDEDE8')
    X=[46,541,1036,1531]
    for k in range(4):
        x=X[k]
        _,title,sec,sub,pale,base,hi=[
            (0,'算法与系统','ALGORITHMS & SYSTEMS','学术讲座   /   报告厅','#E6EBE5','#182C46','#86C8C7'),
            (1,'秋日音乐会','CHAMBER MUSIC','校园艺术季   /   弦乐专场','#FFDED6','#9C422E','#E7AD72'),
            (2,'智能计算','MACHINE INTELLIGENCE','前沿论坛   /   算力与未来','#FAF4E3','#015872','#AAD9BD'),
            (3,'开放实验室','LAB OPEN DAY','实验室开放日   /   自由探索','#232D38','#EDE7DC','#537DB1'),
            (4,'校园慢跑','AUTUMN RUN','学生社团   /   晨跑计划','#F2D565','#1D423B','#FBFCF5'),
            (5,'人机交互','HUMAN & COMPUTER','交叉学科沙龙   /   创新空间','#171E27','#E7DAD0','#BD4B38'),
            (6,'光影校园','PHOTO EXHIBITION','摄影作品展   /   美学空间','#F4EFE6','#342930','#E79950'),
            (7,'读书分享会','BOOK CLUB','阅读与思考   /   学习空间','#203B43','#DCDDBF','#64877E')][4*j+k]
        rect(x+5,172,465,688,'#BCBDB5');rect(x,167,465,688,base)
        txt(x+31,211,title,62,pale,True);txt(x+34,292,sec,23,pale)
        if (k+j)%4==0:
            for i in range(28):
                a=i*pi/14;cx=x+228+cos(a)*103;cy=545+sin(a)*103
                d.ellipse((cx-81,cy-76,cx+81,cy+76),outline=hi,width=3)
        elif (k+j)%4==1:
            for i in range(8):
                for l in range(7):
                    t=(1+sin(l*.6+i*.28))*9+3
                    dots(x+43+i*48,393+48*l,t*2,t*2,hi if i+l<9 else pale)
        elif (k+j)%4==2:
            for i in range(24):
                a=i*pi/12;cx=x+228;cy=545
                line([(cx+cos(a)*185,cy+sin(a)*185),(cx+cos(a+.9)*54,cy+sin(a+.9)*54)],pale,3)
                dots(cx+cos(a)*165-5,cy+sin(a)*165-5,10,10,hi)
        else:
            for i in range(15):
                line([(x+57+i*10,619-i*11),(x+213+i*10,700-i*11),(x+355,544-i*11),(x+190,465-i*7),(x+57+i*10,619-i*11)],hi,3)
        line([(x+31,750),(x+431,750)],pale,2);txt(x+31,780,sub,26,pale,True)
        for px in [x+18,x+446]:dots(px,182,7,7,'#C8C0BC')
    im.save(root/f'poster{j}.png')
for i,txts in enumerate([('可回收物','RECYCLABLE'),('其他垃圾','OTHER WASTE')]):
    im=Image.new('RGB',(384,288),['#265E7C','#384947'][i]);d=ImageDraw.Draw(im)
    if i==0:
        for k in range(3):
            a=tau=pi*2*k/3
            dx,dy=cos(a),sin(a)
            pts=[(192+dx*x-dy*y,88+dy*x+dx*y) for x,y in [(-46,23),(18,23),(18,10),(45,33),(18,57),(18,44),(-35,44)]]
            d.polygon(pts,fill='white')
    else:
        d.rectangle((157,64,227,132),outline='white',width=7);rect(145,50,94,7,'white');rect(178,37,27,7,'white')
        for x in (177,197,217):rect(x,79,4,36,'white')
    d.text((192,189),txts[0],font=font(48,True),fill='white',anchor='mm')
    d.text((192,242),txts[1],font=font(24,True),fill='white',anchor='mm')
    im.save(root/f'bin{i}.png')

"""Vector typesetting for the 1920 x 1080 film, supersampled before compositing."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import sys,os
ROOT=Path(__file__).resolve().parent
save=ROOT/'titles';save.mkdir(exist_ok=True)
fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
S=4
ivory=(254,251,239,255)
gold=(244,206,150,255)
pearl=(243,243,235,255)
def start():
    global im,draw
    im=Image.new('RGBA',(1920*S,1080*S));draw=ImageDraw.Draw(im)
def put(text,font,sz,x,y,space=0,col=ivory,align='left',line=0.):
    f=ImageFont.truetype(str(fonts/font),round(sz*S))
    widths=[f.getlength(v) for v in text]
    w=sum(widths)+(len(text)-1)*space*S
    X=x*S-({'left':0,'right':1,'center':.5}[align])*w
    for c,l in zip(text,widths):
        draw.text((int(X),int(y*S)),c,font=f,fill=col,anchor='ls',stroke_width=round(line*S),stroke_fill=col)
        X+=l+space*S
def out(name):
    im.resize((1920,1080),Image.Resampling.LANCZOS).save(save/(name+'.png'))
start()
put('秋水连廊','STZHONGS.TTF',99,128,818,17.5)
put('BETWEEN TWO WINGS','BASKVILL.TTF',24,133,875,7.05,gold)
out('A')
start()
put('华中科技大学','STZHONGS.TTF',41,128,864,6.5)
put('东校区   /   计算机大楼','msyh.ttc',25,130,922,3.8,pearl)
out('B')
start()
put('独立建模    摄影    作曲    声音设计','msyh.ttc',24,960,778,4.25,pearl,'center')
put('GPT 6.3 astra','BASKVILL.TTF',74,960,879,3.75,ivory,'center')
out('C')

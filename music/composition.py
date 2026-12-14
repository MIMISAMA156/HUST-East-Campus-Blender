"""Between Two Wings | 秋水连廊
Original miniature for piano, chamber strings, harp, clarinet, flute and glockenspiel.
20 bars of 4/4. 80 bpm. One quarter is 0.75 s or 18 film frames at 24 fps.
Loudness shaping, room and instrument rendering live in sampler.py.
"""
from pathlib import Path
import math,random,json,struct
R=Path(__file__).resolve().parent
TITLE='Between Two Wings'
AUTHOR='GPT 6.3 astra'
TRACKS={
    'key': ('Piano | theme',0), 'left':('Piano | resonance',0),
    'hp':('Concert harp',46),'cl':('Clarinet',71),'fl':('Flute',73),
    'vn':('First violins',48),'va':('Violas',48),'vc':('Violoncello section',48),
    'cb':('Contrabass',43),'pizz':('Violins | pizzicato',45),'glock':('Glockenspiel',9)}
BARS=[
    'D add9','A add9 / C#','Bm11','Gmaj9',
    'Em9','A13sus4 - A7','Dmaj9 / F#','Gmaj9',
    'Bm9','Asus4 - A7','D add9','A / C#',
    'Bm11','Em9','D / F#','Gm6 / A - A7',
    'D add9','A / C# - Bm9','Gmaj9 - Gm6','D 6/9']
def note(key):
    if isinstance(key,int):return key
    return 12*(1+int(key[-1]))+'C D EF G A B'.index(key[0])+key.count('#')-key.count('b')
rng=random.Random(27186)
def time(q):
    # Phrase rubato with immovable edit anchors every two bars.
    w=math.pi*q/4
    return .75*q+.027*math.sin(w)-.013*math.sin(2*w)+.009*math.sin(4*w)
events=[]
def put(inst,bar,t,n,beats,v,art='',offset=0):
    q=(bar-1)*4+t
    jitter=rng.gauss(0,.007 if inst in ('key','left','hp') else .013)
    if inst=='key':jitter+=.018
    if inst=='left':jitter-=.005
    if t==0 and bar%2==1:jitter*=.35
    onset=max(.015,time(q)+jitter+offset)
    duration=time(q+beats)-time(q)
    if inst in ('vn','vc','va','cb','cl','fl'):duration+=rng.uniform(-.03,.025)
    events.append(dict(inst=inst,n=note(n),bar=bar,q=round(q,6),t=round(onset,6),duration=round(duration,6),v=v,art=art))
def line(inst,bar,notes):
    for e in notes:put(inst,bar,*e)
# For the opening we hear the fourth lift from E to A over open fifths.
# The little fall through F# is answered on clarinet as the score opens.
line('key',1,[(.13,'D5',1.12,58),(1,'E5',.68,50),(1.52,'A5',2.31,65),(3.28,'F#5',1.13,52)])
line('key',2,[(.02,'E5',1.43,57),(1.46,'B4',.82,39),(2.005,'C#5',.78,48),(2.78,'A4',1.45,42)])
line('key',3,[(.32,'B4',.89,45),(1.04,'D5',1.53,49),(1.71,'F#5',1.82,55),(3.47,'E5',.56,43)])
line('key',4,[(.015,'D5',2.21,55),(1.88,'A4',1,37),(2.47,'B4',1.84,48)])
line('key',5,[(.52,'G4',1.12,42),(1.46,'B4',1.16,50),(2.51,'D5',1.82,54),(3.23,'F#5',.65,41)])
line('key',6,[(.03,'E5',1.6,50),(1.48,'D5',.6,42),(2.0,'C#5',1.54,48),(3.46,'A4',.5,37)])
line('key',7,[(0,'D5',.81,59),(.76,'E5',.67,53),(1.43,'A5',1.46,66),(2.86,'F#5',.9,53),(3.55,'E5',.66,48)])
line('key',8,[(.055,'D5',1.59,50),(1.48,'B4',.71,42),(2.07,'A4',1,41),(3.01,'B4',.75,46),(3.56,'D5',.53,46)])
line('key',9,[(.02,'F#5',2.24,64),(1.94,'E5',.66,50),(2.57,'D5',.85,47),(3.23,'C#5',.82,38)])
line('key',10,[(.045,'B4',1.15,44),(1.01,'A4',1.54,43),(2.39,'G4',.79,37),(3.06,'E4',.81,31)])
# Cut through the glazed elevation into the piano room at bar 11.
# An una corda lower-octave turn carries the theme to the treble register.
line('key',11,[(.06,'D4',1.31,54),(.908,'E4',.81,46),(1.474,'A4',1.98,63),(3.21,'F#4',.86,47),(3.72,'A4',.55,37)])
line('key',12,[(.015,'E5',1.48,55),(1.38,'D5',.54,40),(1.86,'C#5',1.64,46),(2.67,'B4',.68,39),(3.07,'A4',.78,40),(3.56,'C#5',.47,46)])
line('key',13,[(0,'D5',1.18,61),(.93,'E5',.62,49),(1.45,'A5',2.05,68),(3.12,'B5',.82,57),(3.65,'A5',.55,49)])
line('key',14,[(0,'G5',1.66,59),(1.44,'F#5',.84,47),(2.02,'E5',1.15,52),(3.04,'B4',1.12,42)])
line('key',15,[(.02,'A4',1.06,53),(.82,'D5',.95,53),(1.45,'F#5',1.72,65),(2.99,'E5',1.14,53)])
line('key',16,[(0,'D5',1.65,57),(1.5,'Bb4',.64,48),(2.0,'A4',1.05,51),(2.81,'C#5',.85,60),(3.53,'E5',.58,61)])
line('key',17,[(.011,'D5',1.27,66),(.88,'E5',.64,54),(1.44,'A5',2.25,74),(3.20,'F#5',.89,59)])
line('key',18,[(0,'E5',1.29,59),(1.26,'C#5',.89,49),(2.05,'D5',1.26,59),(3.07,'B4',1.04,48)])
line('key',19,[(.13,'A4',1.38,41),(.92,'B4',1.08,44),(2.03,'Bb4',1.07,43),(3.11,'G4',.89,33)])
line('key',20,[(.063,'F#4',2.41,45),(.44,'A4',2.29,33),(.99,'D5',1.97,41)])
# Pedal changes and rolled voicings. The fifth of the left hand is often passed
# to the harp. Notes within a sustained rolled chord are staggered intentionally.
def keys(b,txt):
    for tok in txt.split():
        t,n,d,v=tok.split('/')
        put('left',b,float(t),n,float(d),int(v))
keys(1,'0/D3/4.07/46 0.51/A3/3.47/35 1.03/E4/3.01/30 2.43/F#4/1.69/28 3.03/A3/1/27')
keys(2,'0/C#3/4/41 .56/A3/3.45/33 .95/B3/3/28 2.11/E4/2/28')
keys(3,'0/B2/4.01/44 .54/F#3/3.47/37 1.1/A3/2.97/33 1.54/D4/2.41/37 2.58/F#4/1.46/30 3.04/A3/1/28')
keys(4,'0/G2/4.15/41 .5/D3/3.4/32 1.02/A3/2.96/34 2.57/D4/1.47/36 3.09/F#4/.99/30')
keys(5,'0/E2/3.93/43 .5/B2/3.5/35 .99/G3/3/36 1.53/D4/2.4/31 2.5/F#3/1.55/34 3.02/G3/1/32')
keys(6,'0/A2/4/45 .49/E3/3.46/35 1/B3/1.2/34 1.47/D4/.56/36 2.0/C#4/2.0/32 2.99/E4/.94/32 3.5/G4/.58/29')
keys(7,'0/F#2/3.97/47 .45/A2/3.55/35 .95/D3/3/39 1.48/A3/2.44/37 2.0/E4/2.02/39 3.02/A3/.95/34')
keys(8,'0/G2/4.05/48 .49/D3/3.56/39 1.03/A3/2.95/38 1.49/B3/2.55/36 2.47/F#4/1.56/37 3.05/D4/.99/31')
keys(9,'0/B2/4.06/48 .47/F#3/3.52/41 .98/A3/3.02/36 1.5/C#4/2.44/37 2.0/D4/2.1/39 3.03/F#3/.97/32')
keys(10,'0/A2/3.79/40 .55/E3/3.21/37 1.03/D4/1.27/32 2.05/C#4/1.42/28')
keys(11,'0/D3/4.06/44 .62/A3/3.4/37 1.02/D4/3/30 1.56/F#4/2.27/29 2.47/A3/1.6/33 2.98/D4/1.1/28')
keys(12,'0/C#3/4/45 .52/E3/3.5/33 1.04/A3/2.99/36 1.51/E4/2.56/35 2.17/A3/1.82/31 2.57/B3/1.45/30 3.11/E4/.95/29')
keys(13,'0/B2/4.04/48 .49/F#3/3.52/42 1.03/B3/2.99/35 1.48/D4/2.52/36 2.46/E4/1.61/36 3.01/F#4/.97/39 3.51/A3/.57/30')
keys(14,'0/E2/4/47 .46/B2/3.55/41 .99/E3/3/36 1.53/B3/2.48/39 2.52/D4/1.49/34 3/F#4/1.05/35 3.51/G4/.53/36')
keys(15,'0/F#2/4/49 .49/D3/3.49/42 .97/A3/3/39 1.48/C#4/2.57/40 2.04/D4/1.95/41 2.52/F#4/1.46/34 3.51/A3/.49/35')
keys(16,'0/A2/4/47 .47/D3/1.5/35 1/G3/3/39 1.47/Bb3/.53/40 2/E3/2/42 2.52/G3/1.49/36 3/C#4/1.04/40 3.51/E4/.51/41')
keys(17,'0/D2/4.05/55 .028/A2/3.95/47 .51/D3/3.49/41 1.01/A3/2.96/43 1.47/F#4/2.48/43 2.5/A4/1.5/38 3.18/D4/.9/38')
keys(18,'0/C#3/2.04/48 .52/A3/1.48/38 1.06/E4/.91/36 2/B2/2/46 2.49/F#3/1.53/39 3.06/A3/.97/33')
keys(19,'0/G2/4.01/43 .54/D3/3.47/35 1.03/F#4/.95/32 2/E4/1.98/33 2.54/D4/1.41/26')
keys(20,'0/D2/2.18/25 .033/D3/3.18/37 .079/A3/3.08/32 .153/E4/2.9/28 .59/B3/2.66/23')
# Long bows are independent voices. Sampled sustains overlap at bow changes.
def bow(b,vc=None,va=None,vn=None,cb=None):
    for inst,part in zip(('vc','va','vn','cb'),(vc,va,vn,cb)):
        if not part:continue
        for item in part.split():
            t,n,d,v=item.split('/')
            put(inst,b,float(t),n,float(d),int(v),'bow')
bow(1,'1.2/D3/2.84/35', '2.01/A3/5.91/34','2.42/F#4/1.62/26')
bow(2,'0/C#3/4.08/39',None,'0/E4/4.03/32')
bow(3,'0/B2/4.03/46','0/F#3/4.07/44','0/D4/2.17/37 2/F#4/2.05/39')
bow(4,'0/G2/4.08/47','0/B3/4.1/46','0/A4/4.02/44')
bow(5,'0/E3/4.11/49','0/G3/3.86/47','0/B4/2.06/40 2/A4/2.09/43','0/E2/3.91/35')
bow(6,'0/A2/4.04/46','0/E4/4.15/42','0/G4/4.12/46')
bow(7,'0/F#2/4.08/48','0/A3/4.15/53','0/F#4/2.04/54 2/A4/2.15/51','0/F#1/3.92/39')
bow(8,'0/G2/4.12/53','0/B3/4.04/49','0/B4/3.06/52 3/A4/1.16/46','0/G1/4.04/40')
bow(9,'0/B2/4.07/56','0/D4/3.92/52','0/F#4/1.43/51 1.42/A4/1.06/47 2.48/B4/1.42/50','0/B1/3.97/41')
bow(10,'0/A2/3.03/43','0/E4/2.56/41','0/A4/2.89/44','0/A1/2.31/31')
bow(12,'2.96/A2/1.12/33')
bow(13,'0/B2/4.07/51','0/D4/4.1/48','0/F#4/2.75/48 2.7/A4/1.35/46','0/B1/4/44')
bow(14,'0/E3/4.11/53','0/G3/4.11/53','0/B4/2.04/57 2/G4/2.02/50','0/E2/4.06/45')
bow(15,'0/F#2/4.14/58','0/A3/4/57','0/F#4/1.38/59 1.38/A4/2.61/58','0/F#1/4.02/41')
bow(16,'0/G2/1.86/56 1.86/A2/2.19/59','0/Bb3/2.05/53 2/C#4/2.14/64','0/Bb4/2.07/57 2/A4/2.19/62','0/A1/3.99/50')
bow(17,'0/D3/4.02/63','0/F#3/4.08/61','0/A4/1.48/61 1.38/D5/2.69/68','0/D2/4.02/55')
bow(18,'0/C#3/2.1/53 2/B2/2.07/54','0/E4/2.16/55 2/D4/2.1/52','0/C#5/2.04/58 2/B4/2.06/56','0/C#2/2.08/41 2/B1/1.96/39')
bow(19,'0/G2/4.07/45','0/D4/3.95/44','0/A4/1.79/41 2/G4/2.03/39')
bow(20,'0/D3/1.87/36','0/A3/1.73/33','0/F#4/1.43/29')
# Woodwinds answer the high piano in contrary motion.
line('cl',3,[(.54,'F#4',1.42,37),(1.92,'E4',.86,36),(2.89,'D4',1.17,39)])
line('cl',4,[(.03,'B3',2.22,41),(2.57,'D4',1.06,35)])
line('cl',5,[(.087,'E4',1.42,46),(1.5,'G4',1.14,45),(2.65,'F#4',1.05,38)])
line('cl',6,[(.06,'E4',2.86,39)])
line('fl',7,[(1.37,'F#5',1.01,40),(2.39,'E5',.71,34),(3.08,'D5',1.57,39)])
line('fl',8,[(.87,'B4',1.36,41),(2.42,'D5',1.01,37),(3.54,'E5',.51,38)])
line('fl',9,[(0,'F#5',1.81,43),(2.09,'D5',1.58,40)])
line('fl',10,[(.01,'E5',1.68,37)])
line('cl',13,[(1.5,'F#4',1.01,47),(2.56,'E4',.71,42),(3.24,'D4',.83,46)])
line('cl',14,[(.03,'B3',1.69,44),(2.01,'E4',1.26,47),(3.23,'G4',.71,48)])
line('fl',15,[(0,'A4',.96,39),(.91,'D5',1.13,46),(2.04,'F#5',1.82,47)])
line('fl',16,[(.06,'G5',1.3,48),(1.48,'F5',.53,39),(2,'E5',1.81,48)])
line('fl',17,[(.09,'F#5',1.3,49),(1.46,'A5',1.16,49),(2.61,'F#5',1.24,46)])
line('cl',17,[(.035,'A4',2.86,39),(3.14,'F#4',.85,38)])
line('cl',18,[(0,'E4',1.52,40),(2,'D4',1.57,37)])
line('fl',18,[(.04,'E5',1.75,40),(2.04,'D5',1.74,38)])
# Pizzicato is lightest in the second beat, like a lilting oar stroke.
for b,notes,v in [(5,['B3','E4','G4'],41),(6,['A3','E4','G4'],39),(7,['A3','D4','F#4'],45),
                  (8,['B3','D4','A4'],41),(9,['B3','F#4','D4'],39),
                  (13,['D4','F#4','A4'],43),(14,['B3','G4','F#4'],45),
                  (15,['A3','D4','F#4'],49),(16,['D4','G4','A4'],45),(17,['D4','A4','F#4'],46)]:
    for k,t in enumerate([.53,2.03,3.48]):
        put('pizz',b,t,notes[k],.64,v+[0,2,-6][k])
def harp(bar,beat,step,txt,vol):
    notes=txt.split()
    for j,n in enumerate(notes):
        t=beat+step*j
        put('hp',bar,t,n, min(2.7,max(.94,4.6-t)),vol+(-3,1,0,3)[j%4])
harp(1,2.01,.479,'A3 D4 F#4',28)
harp(2,3.02,.298,'E4 A4 B4',31)
harp(4,2.98,.245,'B3 D4 A4 B4',38)
harp(5,1.03,.512,'B3 G4',32)
harp(6,2.66,.227,'A3 C#4 E4 G4 A4 C#5',41)
harp(7,1.87,.327,'A4 D5 E5 F#5',35)
harp(8,.96,.372,'G3 D4 A4 B4',37)
harp(9,2.42,.348,'B3 F#4 A4',34)
harp(10,.47,.451,'A4 E4',31)
harp(12,3.22,.25,'E4 A4 C#5',28)
harp(13,1.05,.235,'B3 D4 F#4 A4',37)
harp(14,2.44,.236,'E4 G4 B4 D5 E5 F#5',39)
harp(15,.035,.25,'D4 F#4 A4 D5',40)
harp(16,2.11,.226,'A3 C#4 E4 G4 A4 C#5 E5 G5',43)
harp(17,.038,.189,'D3 A3 D4 F#4 A4 D5 E5 A5',52)
harp(18,1.95,.319,'B3 D4 F#4 A4',34)
harp(19,1.99,.375,'D4 G4 Bb4',27)
line('glock',1,[(1.54,'A6',2.25,29)])
line('glock',7,[(1.44,'A6',2.33,29)])
line('glock',13,[(.015,'D6',2,30)])
line('glock',17,[(.041,'D6',1.55,34),(1.49,'A6',2.05,32)])
line('glock',20,[(.99,'D6',1.61,24)])
events.sort(key=lambda a:a['t'])
def varint(n):
    ans=bytes([n&127]);n>>=7
    while n:ans=bytes([128+(n&127)])+ans;n>>=7
    return ans
def packet(meta,string):
    blob=string.encode('utf-8');return bytes([255,meta])+varint(len(blob))+blob
def track(rows):
    blob=bytearray();t=0
    for tm,data in sorted(rows,key=lambda p:p[0]):
        blob+=varint(max(0,tm-t))+data;t=tm
    blob+=varint(max(0,960*80-t))+b'\xff\x2f\x00'
    return b'MTrk'+struct.pack('>I',len(blob))+blob
def output():
    (R/'score.json').write_text(json.dumps(dict(title=TITLE,artist=AUTHOR,bpm=80,bars=BARS,notes=events),indent=2),encoding='utf-8')
    tempo=[(0,packet(3,TITLE)),(0,packet(1,AUTHOR)),(0,b'\xff\x58\x04\x04\x02\x18\x08'),(0,b'\xff\x59\x02\x02\x00'),(0,b'\xff\x51\x03'+(750000).to_bytes(3,'big'))]
    for i,c in enumerate(BARS):tempo.append((i*4*960,packet(6,c)))
    data=track(tempo)
    for ch,(inst,(label,program)) in enumerate(TRACKS.items()):
        if ch>=9:ch+=1
        lines=[(0,packet(3,label)),(0,bytes([192+ch,program]))]
        local=[e for e in events if e['inst']==inst]
        for idx,e in enumerate(local):
            n=int(e['n']);vel=min(117,int(e['v']*1.24))
            onset=round(e['t']*1280)
            off=min(80*960,round((e['t']+e['duration'])*1280))
            again=next((z['t'] for z in local[idx+1:] if z['n']==n),None)
            if again:off=min(off,round(again*1280)-3)
            lines.extend([(onset,bytes([144+ch,n,vel])),(off,bytes([128+ch,n,0]))])
        data+=track(lines)
    (R/'Between_Two_Wings.mid').write_bytes(b'MThd'+struct.pack('>IHHH',6,1,1+len(TRACKS),960)+data)
    print(len(events),'notes',len(data),'MIDI bytes')
if __name__=='__main__':output()

"""Two masters from 16-bit PNG negatives. One output frame per input frame."""
from finish import *
import json,hashlib,csv
OUT.mkdir(exist_ok=True,parents=True)
enc=W/'edit';enc.mkdir(exist_ok=True)
def run(params):
    return subprocess.run(params,check=True,capture_output=True).stdout
def sink(file,edit):
    params=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr48le','-video_size','1920x1080','-r','24','-i','pipe:0','-an','-filter_threads','1','-vf','scale=w=iw:h=ih:out_color_matrix=bt709:in_range=full:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv']
    if edit:params+=['-c:v','prores_ks','-profile:v','3','-vendor','apl0','-pix_fmt','yuv422p10le','-threads','2']
    else:params+=['-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-crf','14','-preset','slow','-tune','film','-g','48','-threads','3']
    params+=['-video_track_timescale','24000',str(file)]
    return subprocess.Popen(params,stdin=subprocess.PIPE)
def quantized(a):return np.rint(np.clip(a,0.,1.)*65535).astype('<u2').tobytes()
def titles(lab,a,f):
    k,t=title(f)
    if t>.00001:
        txt,alpha,b=lab.tags[k]
        shade=.82 if k=='B' else (.74 if k=='C' else .565)
        a*=1.-lab.grad*(shade*t)
        a*=1.-b*(t*.49)
        a+=alpha*t*(txt-a)
    a*=smooth((f-1)/17)*smooth((1440-f)/35)
    return a
def count(file):
    return int(run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','default=nokey=1:noprint_wrappers=1',str(file)]))
def parts(j):
    return enc/f'shot{j+1:02}.mp4',enc/f'master{j+1:02}.mov'
def process(j,lab,follow):
    p,m=parts(j)
    start,end=map(int,cuts[j:j+2])
    if p.exists() and m.exists() and count(p)==count(m)==end-start:return
    def wait(f):
        retry=time.monotonic()
        while not negative(f).exists():
            if not follow or time.monotonic()-retry>400:raise FileNotFoundError(str(negative(f)))
            time.sleep(1.45)
    wait(start)
    p1=p.with_name('w_'+p.name);m1=m.with_name('w_'+m.name)
    pro=sink(m1,True)
    mp4=sink(p1,False)
    st=time.monotonic()
    prev=None
    try:
        with open(enc/f'metrics{j+1:02}.csv','w',newline='') as log:
            w=csv.writer(log)
            for f in range(start,end):
                wait(f)
                im=cv.imread(str(negative(f)),cv.IMREAD_UNCHANGED)
                assert im.shape==(1080,1920,3) and im.dtype==np.uint16
                pix=cv.resize(im,(320,180),interpolation=cv.INTER_AREA).astype('f')/65535.
                delta=0 if prev is None else np.abs(pix-prev).mean()
                prev=pix
                a=lab.expose(im,f)
                pixels=quantized(a)
                checksum=hashlib.sha256(pixels).hexdigest()
                w.writerow([f,j+1,checksum,float(pix.mean()),float(pix.std()),float(delta)])
                log.flush()
                pro.stdin.write(pixels)
                if f in (1,32,84,124,160,201,240,271,295,367,421,457,498,568,591,636,666,677,740,790,821,935,973,1051,1097,1121,1168,1204,1262,1310,1370,1424):
                    cv.imwrite(str(enc/f'still{f:04}.jpg'),np.rint(255*a).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,98])
                mp4.stdin.write(quantized(titles(lab,a,f)) if j in (0,1,11) else pixels)
                if f%24==0:print('Mastered',f,'elapsed',round(time.monotonic()-st,2),flush=True)
    finally:
        for sink_ in (pro,mp4):
            if not sink_.stdin.closed:sink_.stdin.close()
        for sink_ in (pro,mp4):
            if sink_.wait()!=0:raise RuntimeError('Encoding')
    assert count(p1)==count(m1)==end-start
    p1.replace(p);m1.replace(m)
    print('SHOT',j+1,'safely encoded',flush=True)
def assemble():
    from datetime import date
    credit='GPT 6.3 astra'
    for n in [0,1]:
        files=[parts(i)[n] for i in range(12)]
        listfile=enc/('concat'+str(n)+'.txt')
        listfile.write_text(''.join("file '"+x.name+"'\n" for x in files),encoding='utf8')
        file=OUT/('Between_Two_Wings.mp4' if not n else 'Between_Two_Wings_Clean_ProRes.mov')
        tmp=enc/file.name
        params=['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listfile),'-i',str(W/'sound'/'Between_Two_Wings_Mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-metadata','title=秋水连廊 | Between Two Wings','-metadata','artist='+credit,'-metadata','composer='+credit,'-metadata','comment=HUST · East Campus, Wuhan | Modeling, cinematography, original score and sound design by GPT 6.3 astra','-movflags','+faststart','-video_track_timescale','24000']
        params+=(['-c:a','aac','-b:a','320k'] if not n else ['-c:a','pcm_s24le'])
        subprocess.run(params+[str(tmp)],check=True)
        assert count(tmp)==1440
        tmp.replace(file)
        print(file.name,file.stat().st_size,flush=True)
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'run'
    lab=Lab()
    lab.lettering=False
    if mode=='join':assemble()
    elif mode=='test':process(0,lab,False)
    else:
        for j in range(len(cuts)-1):process(j,lab,mode=='follow')
        assemble()

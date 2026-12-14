import sys,subprocess as sp,json,time,math,os
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(2)
src='../../outputs/Between_Two_Wings_Clean_ProRes.mov'
base=Path('../../outputs')
shots=[(144,288),(0,144),(288,432),(432,576),(576,648),(648,720),(720,792),(792,864),(864,936),(936,1008),(1008,1152),(1152,1296),(1296,1440)]
W,H=1920,1080
size=H*W*3//2
def ff(s):return ['ffmpeg','-nostdin','-loglevel','error','-y']+s
def shotframes(a,b):
    raw=sp.check_output(ff(['-ss',f'{a/24:.9f}','-i',src,'-an','-frames:v',str(b-a),'-vf','scale=flags=lanczos+accurate_rnd+full_chroma_int','-pix_fmt','yuv420p','-f','rawvideo','pipe:1']))
    assert len(raw)==size*(b-a),(len(raw),a,b)
    return np.frombuffer(raw,np.uint8).reshape(-1,1620,W)
def encode(name):
    marks=json.loads(Path(name+'.json').read_text())
    frames=marks[-1]
    dur=frames/48
    version='卡点版' if name=='fast' else '一分钟版'
    file=base/('计算机大楼-ReEdit-'+version+'.mp4')
    op=Path('take_'+name+'.mp4')
    cfg='setsar=1,settb=AVTB,setpts=PTS-STARTPTS,fps=48,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    fx='[0:v]'+cfg+'[a];[1:v]'+cfg+'[b];[a][b]concat=n=2:v=1:a=0,fps=48,fade=out:s='+str(frames-(34 if name=='fast' else 48))+':n='+str(33 if name=='fast' else 47)+'[v]'
    args=ff(['-i','header.mp4','-f','rawvideo','-pixel_format','yuv420p','-video_size','1920x1080','-framerate','48','-i','pipe:0','-i',name+'.wav','-filter_complex',fx,'-map','[v]','-map','2:a:0','-c:v','libx264','-threads','10','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_range','tv','-color_trc','bt709','-color_primaries','bt709','-x264-params','keyint=96:min-keyint=12:aq-mode=3:aq-strength=0.74','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-video_track_timescale','48000','-metadata','title=华中科技大学 · 计算机大楼 | Re-edit · '+version,'-metadata','comment=3D modeling and cinematography: GPT 6.3 astra | Alternate cut','-movflags','+faststart',str(op)])
    proc=sp.Popen(args,stdin=sp.PIPE,bufsize=size*4)
    print('Starting',name,flush=True)
    for j,(a,b) in enumerate(shots):
        count=marks[j+1]-marks[j]
        if name=='fast':
            l,r=[(0,143),(11,109),(24,134),(2,141),(0,71),(4,70),(1,69),(1,70),(1,71),(0,71),(13,123),(0,143),(12,143)][j]
        else:l,r=0,b-a-1
        ratio=(r-l)/(count-1)
        # A short ease at the head and the tail, constant motion through the middle.
        amp=[.19,.13,.12,.21,.10,.11,.04,.09,.04,.10,.08,.14,.22][j]
        if name=='long':amp*=.48
        arr=shotframes(a,b)
        for i in range(count):
            u=i/(count-1)
            t=l+(r-l)*(u-amp*math.sin(2*math.pi*u)/(2*math.pi))
            step=ratio*(1-amp*math.cos(2*math.pi*u))
            idx=min(r,int(t));frac=t-idx
            if idx==r or frac<.022:pic=arr[idx]
            elif frac>.978:pic=arr[idx+1]
            else:
                # Continuous shutter resampling, segmented at cuts so unrelated views never cross-blend.
                weight=np.clip((frac-.5)/min(1.,max(.54,step))+.5,0,1)
                if weight==0:pic=arr[idx]
                elif weight==1:pic=arr[idx+1]
                else:pic=cv.addWeighted(arr[idx],1-weight,arr[idx+1],weight,0)
            proc.stdin.write(memoryview(pic))
        del arr
        print(name,j+1,marks[j],count,flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    d=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(op)]))
    v,s=d['streams']
    print('Finished',v['nb_frames'],v['duration'],s['duration'],flush=True)
    assert int(v['nb_frames'])==frames and abs(float(s['duration'])-dur)<.002
    op.replace(file)
if __name__=='__main__':
    for arg in (sys.argv[1:] or ['fast','long']):
        if arg not in ('fast','long'):raise SystemExit('Use fast or long')
        encode(arg)

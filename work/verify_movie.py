"""Decode every frame and both soundtracks. Check the two deliverables against the numbered renders."""
from pathlib import Path
import sys,os,json,csv,subprocess,hashlib,math
W=Path(__file__).resolve().parent
OUT=W.parent/'outputs';sys.path.insert(0,str(W/'libs'))
import cv2 as cv
import numpy as np
from collections import Counter
cv.setNumThreads(2)
def get(args):
    return subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
def sizehash(file):
    with open(file,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def decode(file):
    data=json.loads(get(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
    v=next(item for item in data['streams'] if item['codec_type']=='video')
    a=next(item for item in data['streams'] if item['codec_type']=='audio')
    assert int(v['nb_frames'])==1440 and v['avg_frame_rate']=='24/1' and v['r_frame_rate']=='24/1'
    assert v['width']==1920 and v['height']==1080 and float(v['duration'])==60
    assert int(a['channels'])==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-60)<.026
    assert 'GPT 6.3 astra' in str(data['format']['tags'])
    cmd=['ffmpeg','-v','error','-xerror','-threads','4','-i',str(file),'-vf','scale=320:180:flags=area','-filter_threads','2','-pix_fmt','gray','-an','-f','rawvideo','-']
    frames=np.frombuffer(get(cmd),np.uint8).reshape(-1,180,320)
    assert len(frames)==1440
    luma=frames.mean((1,2));scores=frames.std((1,2))
    hashes=[hashlib.sha256(f.tobytes()).hexdigest() for f in frames]
    assert len(set(hashes[1:-1]))==1438
    assert luma[15:-32].min()>8. and scores[20:-40].min()>9
    delta=np.mean(np.abs(np.diff(frames.astype('int16'),axis=0)),axis=(1,2))
    byshot=[]
    for i,(start,end) in enumerate(zip(cuts,cuts[1:])):
        diff=delta[start-1:end-2]
        byshot.append(dict(shot=i+1,start=start,end=end-1,low_delta=float(diff.min()),median_delta=float(np.median(diff)),high_delta=float(diff.max()),max_change_frame=int(np.argmax(diff)+start+1)))
    snd=np.frombuffer(get(['ffmpeg','-v','error','-xerror','-i',str(file),'-vn','-t','60','-f','f32le','-']),dtype='<f4').reshape(-1,2)
    assert snd.shape==(2880000,2) and np.isfinite(snd).all()
    aud_rms=np.sqrt((snd.reshape(60,48000,2)**2).mean((1,2)))
    assert aud_rms.min()>.0001
    return dict(name=file.name,bytes=file.stat().st_size,sha256=sizehash(file),
        video={k:v[k] for k in ('codec_name','profile','width','height','r_frame_rate','avg_frame_rate','nb_frames','duration','pix_fmt','color_space','color_transfer','color_primaries') if k in v},
        sound={k:a[k] for k in ('codec_name','channels','sample_rate','duration','bits_per_sample') if k in a},
        tag=data['format']['tags'].get('artist'),decoded=len(frames),unique_preview_hashes=len(set(hashes)),min_luma_main=float(luma[15:-32].min()),max_luma_main=float(luma.max()),shots=byshot,
        min_one_second_rms=float(aud_rms.min()),sample_peak=float(abs(snd).max()))
def check_render():
    frames=list(csv.reader((W/'frames.csv').open(encoding='utf8')))
    rows={int(v[0]):v for v in frames}
    assert sorted(rows.keys())==list(range(1,1441))
    metrics=[]
    for i in range(1,13):
        metrics+=list(csv.reader((W/'edit'/f'metrics{i:02}.csv').open(encoding='utf8')))
    assert list(map(lambda x:int(x[0]),metrics))==list(range(1,1441))
    assert len({q[2] for q in metrics})==1440
    assert min(float(q[3]) for q in metrics)>.012
    data=[]
    for i in range(1,14):
        vs=[q for q in rows.values() if int(q[1])==i]
        x=np.array([float(q[3]) for q in vs])
        data.append(dict(shot=i,frames=len(vs),samples=sorted(set(int(q[2]) for q in vs)),seconds=round(float(x.sum()),2),mean_time=round(float(x.mean()),3),max_time=round(float(x.max()),3)))
    return dict(renderer='Blender 4.5.17 LTS / Cycles OptiX',native_size=[1920,1080],total=len(rows),unique_graded_hashes=len({q[2] for q in metrics}),first_written=rows[1][5],last_written=rows[1440][5],renders=data)
cuts=[1,145,289,433,577,649,721,793,865,937,1009,1153,1297,1441]
if __name__=='__main__':
    results=dict(source=check_render())
    for f in ['Between_Two_Wings.mp4','Between_Two_Wings_Clean_ProRes.mov']:
        info=decode(OUT/f);print(f,info['video'],info['sound'],info['decoded'],info['unique_preview_hashes'],flush=True)
        print('Deltas',[(round(s['median_delta'],2),round(s['high_delta'],2),s['max_change_frame']) for s in info['shots']],flush=True)
        results[f]=info
    (W/'film_qc.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')

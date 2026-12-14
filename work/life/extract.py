import json,struct,pathlib
import numpy as np
from PIL import Image
from io import BytesIO
for p in sorted(pathlib.Path(__file__).parent.glob('*.glb')):
    raw=p.read_bytes()
    if not len(raw): continue
    ln=struct.unpack_from('<I',raw,12)[0]; data=json.loads(raw[20:20+ln]);bin=raw[ln+28:]
    arr=np.frombuffer(bin,np.float32,count=data['accessors'][0]['count']*3).reshape(-1,3).copy()
    ht=arr[:,1].max()-arr[:,1].min()
    arr[:,1]-=arr[:,1].min()
    arr=arr[:,[2,0,1]]/ht
    pose=[]
    for z in [.042,.135,.266,.352,.423,.506,.569,.642,.739,.82,.946]:
        part=arr[np.abs(arr[:,2]-z)<.03,:2]
        if not len(part):continue
        a,b,c,d=[int(np.round(x*100)) for x in [*part.min(0),*part.max(0)]]
        pose.append((a,b,c,d))
    face=arr[(arr[:,2]>.87)&(arr[:,2]<.93)]
    foot=arr[arr[:,2]<.07]
    print(p.name, np.round(foot[:,:2].mean(0)*100,2),np.round(face[:,:2].mean(0)*100,2),pose)
    for im in data['images']:
        view=data['bufferViews'][im['bufferView']]
        start=view['byteOffset']
        img=Image.open(BytesIO(bin[start:start+view['byteLength']]))
        img.thumbnail((768,768) if im['name']=='diffuse' else (384,384),Image.Resampling.LANCZOS)
        img.save(p.parent/f'{p.stem}_{im["name"]}.jpg',quality=92)

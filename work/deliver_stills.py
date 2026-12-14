"""Grade the special 4K single-frame renders with the same palette used in the film."""
from finish import *
from PIL import Image,ImageCms
import hashlib,gc
dst=OUT/'4K';dst.mkdir(exist_ok=True)
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
tags={'A':(227,'01_North_Aerial'),'H':(218,'01_The_Wings'),'P':(389,'02_Site_Plan'),'D':(523,'03_Skybridge'),'B':(70,'04_Waterline'),'C':(606,'05_Entrance'),'F':(685,'06_Grand_Piano'),'E':(1373,'07_Blue_Hour'),'G':(1110,'08_Courtyard'),'I':(1158,'09_South_Aerial'),'L':(1158,'10_East_Corner'),'T':(1094,'11_Sunset')}
lab=Lab(3840,2160,lettering=False)
for key in sys.argv[1:] or tags:
    f,name=tags[key]
    path=W/'portfolio'/('plate_'+key+'.png')
    if not path.exists():continue
    im=cv.imread(str(path),cv.IMREAD_UNCHANGED)
    assert im.shape[:2]==(2160,3840)
    a=lab.expose(im,f)
    rgb=cv.cvtColor(np.rint(a*255).astype('uint8'),cv.COLOR_BGR2RGB)
    dest=dst/(('08_South_Aerial' if key=='I' else name)+'.jpg')
    exif=Image.Exif();exif[315]='GPT 6.3 astra';exif[270]='Between Two Wings  /  HUST East Campus  /  Blender Cycles'
    Image.fromarray(rgb).save(dest,quality=97,subsampling=0,exif=exif,icc_profile=icc,optimize=True)
    cv.imwrite(str(W/'portfolio'/('thumb_'+key+'.jpg')),cv.resize(rgb[:,:,::-1],(1024,576),interpolation=cv.INTER_AREA))
    print(name,dest.stat().st_size)
    del im,a,rgb
    gc.collect()

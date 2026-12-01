import json, numpy as np
from PIL import Image, ImageOps
import pillow_heif; pillow_heif.register_heif_opener()
idx=json.load(open('photos_index.json'))
res=[]
for p in idx:
    im=ImageOps.exif_transpose(Image.open('originals_copy/'+p['name'])).convert('L')
    im.thumbnail((1024,1024))
    a=np.asarray(im,dtype=np.float32)
    lap=a[1:-1,1:-1]*-4+a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:]
    # blur score: variance of laplacian, plus max over 4x4 tiles (sharp subject ok)
    h,w=lap.shape; tiles=[lap[i*h//4:(i+1)*h//4,j*w//4:(j+1)*w//4].var() for i in range(4) for j in range(4)]
    g=np.asarray(im.resize((17,16),Image.LANCZOS),dtype=np.float32)
    dh=(g[:,1:]>g[:,:-1]).flatten()
    res.append(dict(id=p['id'],name=p['name'],dt=p['dt'],lap=float(lap.var()),tmax=float(np.percentile(tiles,90)),dh=''.join('1' if x else '0' for x in dh)))
json.dump(res,open('/private/tmp/claude-501/analysis.json','w'))

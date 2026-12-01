import json, numpy as np
from PIL import Image, ImageOps
idx=json.load(open('photos_index.json'))
T=[]
for p in idx:
    im=Image.open('originals_copy/'+p['name']); im.draft('L',(256,256))
    im=ImageOps.exif_transpose(im).convert('L').resize((32,32),Image.BOX)
    T.append(np.asarray(im,np.float32).flatten())
np.save('/private/tmp/claude-501/thumbs.npy',np.array(T))

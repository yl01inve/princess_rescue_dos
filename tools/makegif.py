import numpy as np
from PIL import Image
import artlib as A
fr = np.load('/mnt/disk3/work/21434/temp/princess_rescue_dos/build/frames.npy')
pal = A.PAL.flatten().tolist()
imgs = []
for f in fr:
    im = Image.fromarray(f, mode="P"); im.putpalette(pal); imgs.append(im)
imgs[0].save('/mnt/disk3/work/21434/temp/princess_rescue_dos/demo/preview.gif',
             save_all=True, append_images=imgs[1:], duration=1000//12, loop=0,
             optimize=False, disposal=2)
# poster = title frame
t = fr[-8]
im = Image.fromarray(t, mode="P"); im.putpalette(pal)
im.save('/mnt/disk3/work/21434/temp/princess_rescue_dos/demo/poster.png')
s = fr[250]
im = Image.fromarray(s, mode="P"); im.putpalette(pal)
im.save('/mnt/disk3/work/21434/temp/princess_rescue_dos/demo/scene.png')
print("gif+images done", fr.shape)

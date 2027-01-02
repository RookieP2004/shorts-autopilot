import bpy,sys,glob,os
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]; src,out,w,cols=a[0],a[1],int(a[2]),int(a[3]); h=w*16//9; fs=sorted(glob.glob(src)); rows=-(-len(fs)//cols); A=np.ones((rows*(h+4),cols*(w+4),4),'f')
for i,f in enumerate(fs):
    im=bpy.data.images.load(f); im.scale(w,h); r,c=divmod(i,cols); y=(rows-1-r)*(h+4); A[y:y+h,c*(w+4):c*(w+4)+w]=np.array(im.pixels[:],'f').reshape(h,w,4); bpy.data.images.remove(im)
o=bpy.data.images.new('s',A.shape[1],A.shape[0]); o.pixels=A.ravel(); o.filepath_raw=out; o.file_format='JPEG'; o.save()

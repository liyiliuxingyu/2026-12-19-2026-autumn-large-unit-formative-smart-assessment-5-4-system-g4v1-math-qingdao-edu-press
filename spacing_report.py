#!/usr/bin/env python3
import sys, subprocess, tempfile, os, glob
import numpy as np
from PIL import Image

n=int(sys.argv[1]); nn=f'{n:02d}'
a=2*n+1; b=2*n+2
orig=[f'pages/p{a:02d}_L.png',f'pages/p{a:02d}_R.png',f'pages/p{b:02d}_L.png',f'pages/p{b:02d}_R.png']
tmp=tempfile.mkdtemp(prefix=f'spacing_{nn}_')
subprocess.run(['pdftoppm','-png','-r','250',f'out/test{nn}.pdf',os.path.join(tmp,'cur')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
cur=sorted(glob.glob(os.path.join(tmp,'cur-*.png')))
print(f'测试 {nn}: 原图页 {orig}')
print('page  orig_top orig_bot  cur_top cur_bot  diff_mm   (diff=当前内容底部-原图, 负数=当前底部偏高/偏空)')
for i,(o,c) in enumerate(zip(orig,cur),1):
    A=np.array(Image.open(o).convert('L')); B=np.array(Image.open(c).convert('L'))
    def ext(im):
        h,w=im.shape; x0,x1=int(.22*w),int(.985*w); y0,y1=int(.15*h),int(.93*h)
        reg=im[y0:y1,x0:x1]<70
        idx=np.where(reg.sum(axis=1)>=3)[0]
        return (y0+idx[0], y0+idx[-1]) if len(idx) else (None,None)
    ot,ob=ext(A); ct,cb=ext(B)
    diff=(cb-ob)/9.8425 if ob is not None and cb is not None else None
    print(f'{i}     {ot}      {ob}      {ct}      {cb}      {(round(diff,1) if diff is not None else None)}')
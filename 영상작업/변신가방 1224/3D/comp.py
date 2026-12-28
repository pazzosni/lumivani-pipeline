import cv2,numpy as np
E=cv2.imdecode(np.fromfile(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'E.png'),np.uint8),1)
def clean():
    o=E.astype(np.float32); rng=np.random.default_rng(1)
    for x0,y0,x1,y1 in ((218,545,345,682),(412,572,470,640),(514,556,640,680)):
        L=o[y0:y1,x0-10:x0].mean(1,keepdims=True); Rr=o[y0:y1,x1:x1+10].mean(1,keepdims=True); a=np.linspace(0,1,x1-x0)[None,:,None]; f=L*(1-a)+Rr*a
        w=np.minimum(np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/6,1)[None,:,None]; v=np.minimum(np.arange(y1-y0)[::-1]/6,1)[:,None,None]
        o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-w*v)+(f+rng.normal(0,1.5,f.shape))*w*v
    return o.clip(0,255).astype(np.uint8)
P=clean()
def plate(z,zx,zy,w,h,blur):
    M=np.float32([[z*w/720,0,w/2-zx*z*w/720],[0,z*w/720,h/2-zy*z*w/720]]); o=cv2.warpAffine(P,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    if blur:
        b=cv2.GaussianBlur(o,(0,0),blur); hy=h/2+(700-zy)*z*w/720; a=np.clip((np.arange(h)-(hy-90*z*w/720))/(110*z*w/720),0,1)[:,None,None]; o=(b*(1-a)+o*a).astype(np.uint8)
    return o
def over(bg,f):
    a=f[...,3:].astype(np.float32)/255; return (f[...,:3]*a+bg*(1-a)).clip(0,255).astype(np.uint8)

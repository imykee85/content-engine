"""leaves fade into the morning air like everything else (the shader's own law, from a distance mask)"""
import cv2,numpy as np,os,glob
def fix(raw,msk,out,h):
    a=cv2.imread(raw,-1)[...,:3].astype('f4');m=cv2.imread(msk).astype('f4')[...,1]/255;m=np.where(m<=.04045,m/12.92,((m+.055)/1.055)**2.4);m=cv2.resize(m,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC);s=(np.clip(m,0,1)>.004).astype('f4');cov=np.clip(cv2.GaussianBlur((m>.004).astype('f4'),(0,0),1.0),0,1);d=60+np.clip(m,0,1)*360;f=np.minimum(1-np.exp(-(d-18)/420),.5)*cov*1.25
    H=np.array(h,'f4')*257;f=f[...,None];cv2.imwrite(out,np.clip(a*(1-f)+H*f,0,65535).astype('u2'))
for k,h in(('V',(196,203,207)),('G',(200,203,204))):
    for f in sorted(glob.glob(f'lm{k}/*.png')):
        n=os.path.basename(f);r=f'raw2/{k}/{n}';b=f'raw2/{k}_first/{n}';os.makedirs(os.path.dirname(b),exist_ok=True)
        if not os.path.exists(b):os.rename(r,b)
        fix(b,f,r,h)

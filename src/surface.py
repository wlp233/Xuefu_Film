from pathlib import Path
import numpy as np,cv2
D=Path(__file__).resolve().parents[1]/'assets'/'surfaces'
rng=np.random.default_rng(6709)
N=2048;X=np.arange(N)[None,:];Y=np.arange(N)[:,None]
def noise(h,w=None):
 if not w:w=h
 a=rng.normal(0,1,(h,w)).astype('float32');a=np.pad(a,1,'wrap');return cv2.resize(a,(N+round(2*N/w),N+round(2*N/h)),interpolation=cv2.INTER_CUBIC)[round(N/h):round(N/h)+N,round(N/w):round(N/w)+N]
def write(f,b):
 cv2.imwrite(str(D/f),np.clip(b,0,255).astype('uint8')[:,:,::-1],[int(cv2.IMWRITE_JPEG_QUALITY),97])
def grid(name,nx,ny,tone,grout,stagger=0,width=1.6,irreg=6,rough=170,step=1.0):
 h=Y*(ny/N);w=X*(nx/N)+(np.floor(h)%2)*stagger;k=rng.normal(0,irreg,(ny,nx))[h.astype(int),w.astype(int)%nx];d=np.minimum(np.minimum(h%1,1-h%1)*N/ny,np.minimum(w%1,1-w%1)*N/nx);d+=.17*noise(1003);w=np.clip((d-width/2+1)*.54,0,1);w=w*w*(3-2*w);tex=noise(9)*2.8+noise(42)*2.4+noise(318)*1.8+noise(115)*1.2+noise(1300)*3.;col=np.array(tone)+k[:,:,None];color=col*w[:,:,None]+np.array(grout)*(1-w[:,:,None])+tex[:,:,None];write(name+'.jpg',color);height=cv2.GaussianBlur(w.astype('float32'),(7,7),1.)*step+tex*.0042;dx=cv2.Sobel(height,cv2.CV_32F,1,0)*.34;dy=cv2.Sobel(height,cv2.CV_32F,0,1)*.34;normal=np.stack([-dx,dy,np.ones_like(dx)],-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True);write(name+'_n.jpg',127.5+127.5*normal);write(name+'_r.jpg',np.repeat(np.clip(rough+(1-w)*42+tex*1.6+k,0,255)[:,:,None],3,-1))
grid('schoolred',20,64,(157,64,42),(105,68,60),0,2.7,8,162,.74)
grid('schoolwhite',32,16,(204,202,187),(107,110,108),0,2.3,5,158,.67)
grid('localbrick',10,34,(158,78,53),(197,167,143),.5,3.2,17,177,.63)
grid('squarepave',8,16,(163,157,145),(74,77,71),.5,2.4,11,178,.96)
grid('oldpave',6,12,(128,128,116),(74,77,71),.5,2.9,11,178,.89)
grid('rustgranite',10,7,(154,135,123),(86,78,75),0,2.8,6,152,.81)
grid('alupanel',4,4,(195,197,191),(59,66,72),0,4.6,3,92,.82)
print('Facade surfaces ready')

import numpy as np,json; from pts import C,P
W,H=928,1664
def proj(c,X):
    f,x,y,z,yaw,pit,rol=c; f*=1000; d=X-np.array([x,y,z])
    F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,F)
    R,U=R*np.cos(rol)+U*np.sin(rol),U*np.cos(rol)-R*np.sin(rol); w=d@F
    return np.stack([W/2+f*(d@R)/w,H/2-f*(d@U)/w],-1),w

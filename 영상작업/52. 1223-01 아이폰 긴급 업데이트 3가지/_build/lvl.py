import sys,subprocess,numpy as np
f=sys.argv[1]; d=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-t","5","-i",f,"-ac","1","-ar","48000","-f","f64le","-"],capture_output=True).stdout)
print("mix :"," ".join(f"{i/10:.1f}:{20*np.log10(np.sqrt((d[i*4800:(i+1)*4800]**2).mean())+1e-9):.0f}" for i in range(45)))

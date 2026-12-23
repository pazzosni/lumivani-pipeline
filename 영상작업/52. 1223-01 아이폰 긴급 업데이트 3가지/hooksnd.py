import build_1223 as b, soundfile as sf, numpy as np
h=b.hook_sound(); sf.write("_build/hook_test.wav",h,48000)
print(" ".join(f"{i/10:.1f}:{20*np.log10(np.sqrt((h[i*4800:(i+1)*4800]**2).mean())+1e-9):.0f}" for i in range(31)))

from mech import *
import json; json.dump([dict(m=[list(r) for r in camera(i/30)[0]],l=camera(i/30)[1]) for i in range(241)],open("cams.json","w"))

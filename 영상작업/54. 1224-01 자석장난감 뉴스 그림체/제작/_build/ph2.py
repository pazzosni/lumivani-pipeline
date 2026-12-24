import sys; sys.path.insert(0, r"H:\LUMIVANI\tools\kokoro_py")
from kokoro_onnx.tokenizer import Tokenizer
t=Tokenizer()
for s in ["sold on Sheein.","Lumivani","Loomy?","Bonny,","at C P S C dot gov, slash recalls.","go to the E R.","recalled","magnetic fidget balls","tear the intestines"]: print(s,"→",t.phonemize(s,"en-us"))

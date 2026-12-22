"""j14를 대기열 '앞'에 한꺼번에 넣고 기다린다"""
import sys,os,json,random,shutil,time
sys.path.insert(0,r"H:\LUMIVANI\comfyui"); import gen; gen.use_3d(); H=os.path.dirname(os.path.abspath(__file__))
R={"lumi":gen.LUMI,"bani":gen.BANI}; ids=[]
for j in json.load(open(os.path.join(H,sys.argv[1]),encoding="utf-8")):
    for i in range(j["n"]):
        g=gen.load("qwen_edit_api.json")
        for k,r in enumerate(j["refs"],1):
            nm=f"image{k}"; p=gen.upload(R.get(r) or os.path.join(H,r))
            if k==1: g[nm]["inputs"]["image"]=p
            else:
                g[nm]={"class_type":"LoadImage","inputs":{"image":p}}
                for n in("positive","negative"): g[n]["inputs"][nm]=[nm,0]
        g["positive"]["inputs"]["prompt"]=j["prompt"]; g["latent"]["inputs"].update(width=768,height=1344); q=g["sampler"]["inputs"]; q["seed"]=random.randrange(2**48)
        for L in j.get("lora",[]): g["cl_"+L]={"class_type":"LoraLoaderModelOnly","inputs":{"model":q["model"],"lora_name":gen.CL[L][0],"strength_model":1.0}}; q["model"]=["cl_"+L,0]
        g["save"]["inputs"]["filename_prefix"]="lumivani/1222-02/"+j["name"]
        ids.append((j["name"],gen.api("/prompt",{"prompt":g,"client_id":"lumivani-gen","front":True},timeout=300)["prompt_id"]))
print("넣음",len(ids),flush=True)
for nm,pid in ids:
    while True:
        try: h=gen.api("/history/"+pid,timeout=60).get(pid)
        except Exception: h=None
        if h: break
        time.sleep(2)
    for o in h["outputs"].values():
        for f in o.get("images",[]): d=gen.unused(os.path.join(H,"후보"),nm,".png"); shutil.copy2(os.path.join(gen.OUTROOT,f["subfolder"],f["filename"]),d); print("완료",os.path.basename(d),flush=True)

"""고른 그림 고치기 (Qwen Image Edit). 작업.json: [{"name","imgs":[..],"p","n"}] -> sf-test_<name>_NN.png"""
import sys,json,random,shutil,os
sys.path.insert(0,r"H:\LUMIVANI\comfyui"); import gen
gen.ensure_server()
for j in json.load(open(sys.argv[1],encoding="utf-8")):
    for i in range(j.get("n",3)):
        g=gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"]=gen.upload(j["imgs"][0])
        for k,r in enumerate(j["imgs"][1:],2):
            g[f"image{k}"]={"class_type":"LoadImage","inputs":{"image":gen.upload(r)}}
            for n in ("positive","negative"): g[n]["inputs"][f"image{k}"]=[f"image{k}",0]
        g["positive"]["inputs"]["prompt"]=j["p"]+" Photorealistic live-action science fiction film still, 35mm film grain, cool blue-gray fog, matte natural textures, dark lower fifth, no text, no logo."
        sd=random.randrange(2**48); g["latent"]["inputs"].update(width=768,height=1344); g["sampler"]["inputs"]["seed"]=sd
        g["save"]["inputs"]["filename_prefix"]="lumivani/sf-test/"+j["name"]
        fs,sec=gen.run(g)
        for f in fs:
            d=gen.unused(".","sf-test_"+j["name"],".png"); shutil.copy2(f,d); print("완료",d,"%.1f초"%sec,"seed=%d"%sd,flush=True)

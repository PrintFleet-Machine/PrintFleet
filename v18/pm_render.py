import json,sys
PM="C:/Users/USER/AppData/Local/Temp/solidcraft-mcp-22600-b0166b0/printme"
T="C:/Users/USER/AppData/Local/Temp/solidcraft-mcp-22600-b0166b0"
L=json.load(open(PM+"/pm_layers.json")); IN=25.4
a,b=int(sys.argv[1]),int(sys.argv[2])
cams={"pmA":{"target":[640,780,1240],"yaw":-1.2,"pitch":0.28,"distance":6400,"fov":0,"up":"z"},
      "pmS":{"target":[640,660,1230],"yaw":-1.5708,"pitch":0,"distance":4500,"fov":0,"up":"z"}}
C=[]
if a==1:
    C.append({"command":"browser.visibility","params":{"visible":False,"items":sum(L.values(),[])}})
else:
    C.append({"command":"browser.visibility","params":{"visible":True,"items":sum([L[str(k)] for k in range(1,a)],[])}})
    C.append({"command":"browser.visibility","params":{"visible":False,"items":sum([L[str(k)] for k in range(a,71)],[])}})
for k in range(a,b+1):
    C.append({"command":"browser.visibility","params":{"visible":True,"items":L[str(k)]}})
    C.append({"command":"joint.drive","params":{"joint":"Shelf Drop","index":1,"value":(70-k)*IN,"quiet":True}})
    for d,cam in cams.items():
        C.append({"command":"motion.export_animation","params":{"study":"V18 Nose to Tail","path":f"{T}/{d}/L{k:02d}","samples":5,"width":800,"height":640,"grid":False,"axes":False,"camera":cam}})
json.dump({"commands":C},open(f"{PM}/pm_r_{a:02d}.json","w"))
print(len(C))

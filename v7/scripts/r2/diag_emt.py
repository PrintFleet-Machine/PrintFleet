import sys, math
sys.path.insert(0, ".")
FR0=sys.argv[1] if len(sys.argv)>1 else "400"; sys.argv=["x","."]
import gen_tower7_emt as G
FR=int(FR0)
sys.argv=["x","."]
orig=G.step
def step(D,f,ctx):
    if f==FR:
        pos=[G.at(q["rt"],q["s"]) for q in D]
        bx=[G.boxes(*p) for p in pos]
        fut=[G.sweep(q) for q in D]
        print(ctx)
        for i,q in enumerate(D):
            ld=G.leaders(D,i)
            rt,s=G.adv(q,4); b=G.boxes(*G.at(rt,s))
            bad=[]
            for j in range(len(D)):
                if j==i: continue
                ob=[bx[j]]+(fut[j] if j in ld else [])
                for k,o in enumerate(ob):
                    g=G.gap(b,o); g0=G.gap(bx[i],o)
                    if g<G.MARGIN and g<g0: bad.append((j+1,k,round(g,1),round(g0,1))); break
            hold=""
            print(i+1, q["rt"], round(q["s"]%G.L) if q["rt"]=="M" else round(q["s"]), [round(x) for x in pos[i]], "v",round(q["v"],1),"dest",q["dest"],"ld",[j+1 for j in ld],"blk",bad, "lock",q["lock"],"served",q["served"])
        raise SystemExit
    orig(D,f,ctx)
G.step=step
G.simulate(FR+5)

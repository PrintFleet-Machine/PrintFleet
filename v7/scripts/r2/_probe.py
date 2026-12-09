import sys; sys.argv=["x","/tmp"]
import gen_tower7_tt as G
H,PL,marks,T,EV=G.simulate()
print("L",round(G.L),"T",T,marks)
print([ (i,f,ph) for i,f,ph in PL])

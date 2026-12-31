from math import atan2, degrees, hypot
from itertools import product
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

def turn(a,n,b): return abs((degrees(atan2(b[1]-n[1],b[0]-n[0])-atan2(n[1]-a[1],n[0]-a[0]))+180)%360-180)
def quad(p,c,q,t): return ((1-t)**2*p[0]+2*t*(1-t)*c[0]+t*t*q[0], (1-t)**2*p[1]+2*t*(1-t)*c[1]+t*t*q[1])
def segments(P,flags,ids):
    pts=[]; k=len(ids)
    for j,i in enumerate(ids):
        q=ids[(j+1)%k]; pts.append((P[i],flags[i]&1))
        if not flags[i]&1 and not flags[q]&1: pts.append((((P[i][0]+P[q][0])/2,(P[i][1]+P[q][1])/2),1))
    s=next(i for i,p in enumerate(pts) if p[1]); pts=pts[s:]+pts[:s]+[pts[s]]; out=[]; i=0
    while i<len(pts)-1:
        if pts[i+1][1]: a,b=pts[i][0],pts[i+1][0]; out.append((a,((a[0]+b[0])/2,(a[1]+b[1])/2),b)); i+=1
        else: out.append((pts[i][0],pts[i+1][0],pts[i+2][0])); i+=2
    return out
def sampled(P,flags,ids,near):
    return [quad(*s,t/24) for s in segments(P,flags,ids) if any(abs(v[0]-near[0])<60 and abs(v[1]-near[1])<60 for v in s) for t in range(25)]
def off_line(p,poly):
    best=1e9
    for a,b in zip(poly,poly[1:]):
        u=(b[0]-a[0],b[1]-a[1]); l=u[0]*u[0]+u[1]*u[1]; t=0 if not l else max(0,min(1,((p[0]-a[0])*u[0]+(p[1]-a[1])*u[1])/l)); best=min(best,hypot(p[0]-a[0]-t*u[0],p[1]-a[1]-t*u[1]))
    return best
def straighten(font, most=25, reach=1.0):
    glyf=font['glyf']
    moves=lambda r:sorted(range(-r,r+1),key=abs)
    for name in glyf.keys():
        g=glyf[name]
        if g.numberOfContours<1: continue
        P=list(g.coordinates); O=list(P); flags=g.flags; start=0; changed=False
        for end in g.endPtsOfContours:
            ids=list(range(start,end+1)); start=end+1; k=len(ids)
            if k<4: continue
            for again in (0,1):
              for j,i in enumerate(ids):
                if not flags[i]&1: continue
                p,q=ids[j-1],ids[(j+1)%k]; a,n,b=P[p],P[i],P[q]
                if flags[p]&1 and flags[q]&1: continue
                t=turn(a,n,b)
                if not .9<t<most or min(hypot(n[0]-a[0],n[1]-a[1]),hypot(b[0]-n[0],b[1]-n[1]))<2: continue
                cand=[]
                for dn in product(moves(2),repeat=2):
                    m=(n[0]+dn[0],n[1]+dn[1])
                    for da in product(moves(2) if not flags[p]&1 else [0],repeat=2):
                        x=(a[0]+da[0],a[1]+da[1])
                        for db in product(moves(2) if not flags[q]&1 else [0],repeat=2):
                            y=(b[0]+db[0],b[1]+db[1]); u=turn(x,m,y)
                            if u<.9 or u<t-.5: cand.append((u>=.9, sum(map(abs,(*dn,*da,*db))) if u<.9 else u, u, m,x,y))
                cand.sort()
                near=[ids[(j+v)%k] for v in (-2,-1,0,1,2)]; round_=[(ids[(j+v-1)%k],h,ids[(j+v+1)%k]) for v,h in zip((-2,-1,0,1,2),near) if flags[h]&1 and not (flags[ids[(j+v-1)%k]]&1 and flags[ids[(j+v+1)%k]]&1)]
                def tipped(m,x,y):
                    at=lambda h:m if h==i else x if h==p else y if h==q else P[h]; bends=[turn(at(e),at(h),at(f)) for e,h,f in round_ if min(hypot(at(h)[0]-at(e)[0],at(h)[1]-at(e)[1]),hypot(at(f)[0]-at(h)[0],at(f)[1]-at(h)[1]))>=2]
                    return sum(v for v in bends if .9<v<most)
                now=tipped(n,a,b); found=sorted((v,c) for c in cand[:400] if (v:=round(tipped(*c[3:]),3))<now-.3)
                was=sampled(O,flags,ids,n)
                for _,(_,_,u,m,x,y) in found[:40]:
                    Q=list(P); Q[i],Q[p],Q[q]=m,x,y
                    new=sampled(Q,flags,ids,n)
                    d=max((off_line(v,was) for v in new if abs(v[0]-n[0])<30 and abs(v[1]-n[1])<30),default=0)
                    if d<=reach: P=Q; changed=True; break
        if changed: g.coordinates=GlyphCoordinates(P); g.recalcBounds(glyf); font['hmtx'][name]=font['hmtx'][name][0],g.xMin

from math import cos,pi,sin,tan
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from . import kern, letters as L, signs
from .rules import FAMILY, VERSION

def make(to):
    EM=2000; D=1600; U=2; C=D*U; R=D/2; UP,RIGHT=.01,.0125; SIZE={1:1,2:.88,3:.62}; STRONGER={1:1,2:1.06,3:1.2}; hand=signs.hand
    def figures(n):
        k=STRONGER[n]; signs.hand=lambda c,w:(lambda h:(h[0]*k,h[1]*k,h[2],h[3]))(hand(c,w)) if c.isdigit() else hand(c,w)
        for m in (kern.pairs,kern.apart,L.seams,L.spotted):
            if hasattr(m,'cache_clear'): m.cache_clear()
        L.STEMS.clear(); out={c:L.letter(c,500) for c in '0123456789'}; signs.hand=hand; return out
    F={n:figures(n) for n in (1,2,3)}
    def draw(P,pen):
        for g in P:
            pen.moveTo(g[0][0])
            for e in g: pen.lineTo(e[1]) if len(e)==2 else pen.curveTo(*e[1:])
            pen.closePath()
    def disc(pen,r,way,N=16):
        t=4/3*tan(pi/(2*N))*r; at=lambda i:(cos(2*pi*i/N)*r,way*sin(2*pi*i/N)*r); go=lambda i:(-sin(2*pi*i/N)*t,way*cos(2*pi*i/N)*t); on=lambda *q:tuple((R+x,R+y) for x,y in q)
        pen.moveTo(*on(at(0)))
        for i in range(N): (a,b),(c,d),(u,v),(p,q)=at(i),at(i+1),go(i),go(i+1); pen.curveTo(*on((a+u,b+v),(c-p,d-q),(c,d)))
        pen.closePath()
    glyphs,adv,order={},{},[]
    def add(name,width,make):
        pen=TTGlyphPen(glyphs); make(pen); glyphs[name]=pen.glyph(); adv[name]=round(width); order.append(name)
    def outline(k,make): return lambda pen: make(TransformPen(Cu2QuPen(pen,.35),(U*k,0,0,U*k,0,0)))
    add('.notdef',EM,lambda p:None); add('space',EM/4,lambda p:None)
    add('ring',C,outline(1,lambda p:(disc(p,R,-1),disc(p,R-D/16,1))))
    for n in (1,2,3):
        for c in '0123456789': add('f%d%s'%(n,c),F[n][c][1]*SIZE[n]*U,outline(SIZE[n],lambda p:draw(F[n][c][0],p)))
    def parts(s): 
        x=0; out=[]
        for c in s: out.append((c,x)); x+=F[len(s)][c][1]*SIZE[len(s)]
        return out
    def place(s):
        k=SIZE[len(s)]; b,m=BoundsPen(None),StatisticsPen()
        for pen in (b,m):
            for c,x in parts(s): draw(F[len(s)][c][0],TransformPen(pen,(k,0,0,k,x,0)))
        x0,y0,x1,y1=b.bounds; bx,by=(x0+x1)/2,(y0+y1)/2; w=1/3 if s=='7' else 1/2
        return R+RIGHT*D-(bx+w*(m.meanX-bx)), R+UP*D-(by+w*(m.meanY-by))
    def put(pen,name,x,y): pen.addComponent(name,(1,0,0,1,round(x*U),round(y*U)))
    for i in range(100):
        s=str(i); x,y=place(s)
        def sign(pen):
            put(pen,'ring',0,0)
            for c,dx in parts(s): put(pen,'f%d%s'%(len(s),c),x+dx,y)
        add('c'+s,C,sign)
    step=F[3]['0'][1]*SIZE[3]*.95; y=R+UP*D-710*SIZE[3]/2
    for side,k in ((-1,'l'),(0,'m'),(1,'r')):
        for c in '0123456789':
            b=BoundsPen(None); draw(F[3][c][0],b); x=R+RIGHT*D/2+side*step-(b.bounds[0]+b.bounds[2])/2*SIZE[3]
            def third(pen):
                if side<0: put(pen,'ring',0,0)
                put(pen,'f3'+c,x-(0 if side<0 else D),y)
            add(k+c,C if side<0 else 0,third)
    fb=FontBuilder(EM,isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({32:'space',**{48+i:'f1%d'%i for i in range(10)}}); fb.setupGlyf(glyphs)
    table=fb.font['glyf']; fb.setupHorizontalMetrics({g:(adv[g],getattr(table[g],'xMin',0) or 0) for g in order}); fb.setupHorizontalHeader(ascent=C,descent=0)
    family = f'{FAMILY} Circled'; plain = family.replace(' ', '')
    fb.setupNameTable(dict(copyright='Copyright 2026 The Rapier Sans Project Authors (https://github.com/jackskip22/rapier-sans)', familyName=family, styleName='Regular', uniqueFontIdentifier=f'{plain}-Regular {VERSION}', fullName=f'{family} Regular', version='Version ' + VERSION, psName=f'{plain}-Regular', designer='Jack Skipworth', vendorURL='https://rapier.website', licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org', licenseInfoURL='https://openfontlicense.org'), mac=False)
    fb.setupOS2(version=4,sTypoAscender=C,sTypoDescender=0,sTypoLineGap=0,usWinAscent=C,usWinDescent=0,fsSelection=0x1C0,usWeightClass=400,fsType=0); fb.setupPost(keepGlyphNames=False)
    subs=lambda name,rules:'lookup %s { %s } %s;'%(name,' '.join(rules),name); ten=range(10)
    addOpenTypeFeaturesFromString(fb.font,'@d=[%s];'%' '.join('f1%d'%i for i in ten)+subs('TWO',['sub f1%d f1%d by c%d;'%(i//10,i%10,i) for i in range(10,100)])+subs('ONE',['sub f1%d by c%d;'%(i,i) for i in ten])+''.join(subs(k.upper(),['sub f1%d by %s%d;'%(i,k,i) for i in ten]) for k in 'lmr')+"""feature calt {
    lookup THREE { ignore sub @d @d'; ignore sub @d' @d @d @d; sub @d' lookup L @d' lookup M @d' lookup R; } THREE;
    lookup PAIR { ignore sub @d @d'; ignore sub @d' @d @d; sub @d' lookup TWO @d'; } PAIR;
    lookup LONE { ignore sub @d @d'; ignore sub @d' @d; sub @d' lookup ONE; } LONE; } calt;""")
    fb.updateHead(fontRevision=float(VERSION), created=3880864800, modified=3880864800); fb.font.recalcTimestamp = False; fb.font.flavor = 'woff2'; fb.font.save(to)

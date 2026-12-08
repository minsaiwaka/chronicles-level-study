# Detailed geometry for museum collection models. Functions use the mesh builder's local frame.
def smoothprofile(points,steps=4):
    """Centripetal-like Hermite interpolation, with componentwise limited tangents."""
    p=np.asarray(points,float);d=np.diff(p,axis=0);m=np.zeros_like(p);m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(p)-1):
        for j in range(2):
            a,b=d[i-1,j],d[i,j]
            if a*b>0:m[i,j]=2*a*b/(a+b)
    return [tuple((2*t**3-3*t*t+1)*p[i]+(t**3-2*t*t+t)*m[i]+(-2*t**3+3*t*t)*p[i+1]+(t**3-t*t)*m[i+1]) for i in range(len(d)) for t in np.arange(steps)/steps]+[tuple(p[-1])]
def body(points,tile,n=104):lat(smoothprofile(points),tile,n)
def bead(x,y,z,rx,ry,rz,tile):
    rings=[[(x+rx*math.cos(t)*math.cos(a),y+ry*math.cos(t)*math.sin(a),z+rz*math.sin(t)) for a in np.arange(24)*2*pi/24] for t in np.linspace(-1.54,1.54,12)]
    surface(rings,24,tile)
def band(r,z,wire,tile):
    lat([(r+wire*math.cos(t),z+wire*math.sin(t)) for t in np.linspace(0,2*pi,11)[:-1]]+[(r+wire,z)],tile,96,False)
def porcelain():
    body([(.37,-.77),(.45,-.77),(.47,-.71),(.47,-.65),(.67,-.50),(.79,-.21),(.83,.11),(.76,.37),(.55,.56),(.37,.61),(.35,.70),(.38,.73),(.38,.76),(.32,.76),(.31,.67),(.34,.59),(.53,.53),(.70,.34),(.77,.10),(.73,-.23),(.59,-.47),(.32,-.58),(.07,-.59)],8)
    for r,z in ((.465,-.70),(.37,.74)):band(r,z,.009,14)
def belt():
    path=[(-1.08,.08,.15),(-.96,.08,.09),(-.82,.08,.04),(-.61,.06,.01),(-.25,.03,-.02),(.18,.0,-.03),(.52,0,.01),(.78,0,.11),(.92,0,.26),(.91,0,.38),(.81,0,.40),(.76,0,.34)]
    rows=[]
    widths=[.09,.15,.23,.26,.22,.18,.12,.072,.064,.073,.065,.04]
    for (x,y,z),r in zip(path,widths):rows.append([(x,y+r*math.cos(a),z+.08*math.sin(a)) for a in np.arange(28)*2*pi/28])
    surface(rows,28,0)
    for side in (-1,1):
        p=[(x,.045+side*(.072+.035*math.cos((x+.9)*15)),.075+.017*(x+.5)**2) for x in np.linspace(-.91,.44,60)]
        pipe(p,.011,12,8)
    k=len(verts);body([(.11,-.27),(.14,-.23),(.07,-.18),(.065,-.07)],0,40);shiftpart(k,'Z',0,(-.61,.05,0))
    shiftpart(0,'X',pi*.30,(0,0,0))
def cups():
    for sign in (-1,1):
        k=len(verts);profile=smoothprofile([(.24,-.30),(.29,-.31),(.34,-.24),(.41,-.04),(.44,.16),(.45,.23),(.43,.26),(.38,.24),(.36,.06),(.27,-.15),(.07,-.20)],8)
        rows=[]
        for j,(r,z) in enumerate(profile):
            row=[]
            for a in np.arange(80)*2*pi/80:
                raised=0 if j>42 else .015*math.exp(-((z-.03*math.sin(5*a))/.040)**2)
                row.append(((r+raised)*math.cos(a),(r+raised)*math.sin(a),z))
            rows.append(row)
        surface(rows,80,9);shiftpart(k,'Z',0,(sign*.47,0,0))
    for sign in (-1,1):
        pipe([(sign*.80,0,.12),(sign*1.01,0,.16),(sign*1.11,0,.30),(sign*1.08,0,.42),(sign*.98,0,.45),(sign*.93,0,.37)],.045,9)
    slab([(.29,.11,.04,-.16),(.34,.14,.05,-.08),(.35,.13,.05,-.02)],9)
def boxcarving():
    slab([(.76,.36,.09,-.39),(.82,.42,.12,-.34),(.85,.44,.14,.16),(.84,.43,.14,.19)],10)
    slab([(.83,.425,.14,.205),(.86,.44,.15,.24),(.81,.41,.14,.30),(.68,.31,.11,.39)],11)
    for side in (-1,1):
        pipe([(x,side*.438,-.12+.103*math.sin(x*8)) for x in np.linspace(-.69,.70,74)],.024,11,10)
        bead(side*.54,-.08,.40,.106,.11,.047,10)
    for x in (-.22,.22):
        bead(x,0,.412,.075,.077,.054,10)
        pipe([(x-.07,-.16,.401),(x,0,.409),(x+.09,-.13,.403)],.021,10)
def squaremirror():
    lat([(.96,-.055),(1,-.038),(1,.012),(.971,.062),(.905,.06),(.89,.04)],0,120)
    for r in (.39,.86,.92):band(r,.054,.016,1)
    for side in (-1,1):
        pipe([(-.291,side*.291,.045),(.291,side*.291,.045)],.015,1,10)
        pipe([(side*.291,-.291,.045),(side*.291,.291,.045)],.015,1,10)
        for angle in range(4):
            k=len(verts);pipe([(side*.10,.49,.045),(side*.21,.49,.045),(side*.21,.62,.045)],.018,1,10)
            shiftpart(k,'Z',angle*pi/2,(0,0,0))
    for i in range(8):
        a=(i+.5)*pi/4;bead(.695*math.cos(a),.695*math.sin(a),.05,.056,.056,.055,1)
    pipe([(.16*math.cos(t),0,.022+.14*math.sin(t)) for t in np.linspace(0,pi,22)],.047,0)
    shiftpart(0,'X',pi/2,(0,0,0))
def limb(path,tile):
    centers=[Vector(p[:3]) for p in path];rows=[]
    for i,(c,(_,_,_,r,w)) in enumerate(zip(centers,path)):
        t=(centers[min(i+1,len(path)-1)]-centers[max(0,i-1)]).normalized()
        b=Vector((0,1,0));a=b.cross(t).normalized();b=t.cross(a).normalized()
        rows.append([tuple(c+a*(r*math.cos(u))+b*(w*math.sin(u))) for u in np.arange(32)*2*pi/32])
    surface(rows,32,tile)
def horse():
    limb([(-.89,0,.17,.16,.18),(-.76,0,.16,.35,.31),(-.48,0,.13,.39,.33),(-.12,0,.17,.33,.28),(.17,0,.21,.33,.27),(.40,0,.28,.32,.25),(.55,0,.35,.23,.20)],13)
    limb([(.27,0,.29,.28,.22),(.45,0,.48,.26,.20),(.57,0,.73,.21,.16),(.72,0,.89,.17,.13),(.84,0,.91,.13,.13)],13)
    limb([(.73,0,.90,.15,.13),(.84,0,.91,.17,.14),(.94,0,.81,.17,.13),(1.02,0,.66,.115,.10),(1.09,0,.57,.089,.11),(1.10,0,.53,.065,.10)],13)
    for sy in (-1,1):
        y=sy*.18
        limb([(-.61,y,.23,.22,.145),(-.57,y,-.06,.17,.12),(-.68,y,-.27,.10,.082),(-.80,y,-.42,.068,.066),(-.73,y,-.68,.046,.048),(-.74,y,-.77,.066,.055)],13)
        lifted=sy<0
        mid=.55 if lifted else .37; tip=.30 if lifted else .43;h=-.42 if lifted else -.77
        limb([(.36,y,.22,.19,.14),(.33,y,-.04,.145,.105),(mid,y,-.23,.079,.075),(mid+.035,y,-.28,.069,.061),(tip,y,h+.06,.048,.050),(tip,y,h,.062,.060)],13)
        for x,z in ((-.74,-.775),(tip,h)):bead(x+.025,y,z,.092,.063,.050,10)
        limb([(.75,sy*.09,.99,.05,.035),(.72,sy*.114,1.10,.042,.03),(.75,sy*.12,1.155,.013,.01)],13)
        bead(.89,sy*.135,.864,.028,.013,.024,10)
        pipe([(.78,sy*.138,.94),(.90,sy*.147,.82),(1.05,sy*.107,.59)],.016,9)
    limb([(-.77,0,.35,.10,.085),(-.90,.005,.40,.081,.073),(-1.01,.012,.48,.07,.058),(-1.09,.02,.60,.035,.03)],10)
    limb([(.24,0,.43,.072,.083),(.40,0,.62,.076,.07),(.54,0,.81,.065,.06),(.69,0,.962,.045,.05)],10)
    for sy in (-1,1):
        limb([(-.33,sy*.23,.40,.10,.10),(-.23,sy*.31,.31,.13,.034),(-.15,sy*.34,.14,.11,.03),(-.08,sy*.33,.025,.074,.02)],9)
    for side in (-1,1):
        bead(1.103,side*.081,.577,.024,.025,.015,10)
        for j in range(4):
            k=j*.049
            pipe([(-.35+k,side*.292,.37),(-.29+k,side*.333,.25),(-.21+k,side*.352,.11)],.007,11,8)
    for j in range(8):
        u=j/8
        pipe([(.31+.35*u,0,.52+.38*u),(.30+.35*u,-.077,.51+.38*u),(.28+.35*u,-.102,.48+.38*u)],.008,11,8)
    bead(-.15,0,.489,.255,.23,.08,10)
def forehead():
    # Tapered shield with a lenticular ridge and cast loops on the reverse.
    rows=[]
    for z,r in [(-.92,.028),(-.83,.12),(-.60,.22),(-.32,.28),(-.05,.33),(.19,.43),(.38,.44),(.57,.32),(.75,.16),(.81,.08)]:
        rows.append([(r*math.cos(a),(.065+.12*(r/.44))*math.sin(a),z) for a in np.arange(48)*2*pi/48])
    surface(rows,48,0)
    pipe([(0,-.105,-.70),(0,-.16,-.25),(0,-.188,.18),(0,-.176,.40),(0,-.117,.68)],.016,1)
    for z in (-.38,.30):
        pipe([(-.15,.11,z),(-.13,.26,z),(0,.29,z),(.13,.26,z),(.15,.11,z)],.036,0)
    for sy in (-1,1):
        pipe([(sy*(.08+.20*math.sin(t)),-.163,z) for t,z in zip(np.linspace(0,pi,42),np.linspace(-.19,.53,42))],.015,1)

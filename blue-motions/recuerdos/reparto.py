from math import *
from motor_v2 import M, BLUE_V2_PALETTE, viseme_from_char


def blue_joven(
    studio,
    G,
    palette=BLUE_V2_PALETTE,
    is_blue=True,
    mood=0.35,
    run=0.0,
    arms=(0.0, 0.0),
    elbows=(-0.20, -0.20),
    look=0.0,
    tilt=0.0,
    yaw=0.0,
    stretch=1.0,
    blink=1.0,
    viseme=None,
    sweat=False,
    t=0.0,
    lean=0.0,
    torso_yaw=0.0,
    phase=0.0,
    tired=0.0,
    shut=0.0,
    sitting=False,
    gait=None,
    arm_curl=0.0, rol="Blue",
):
    """Rig oficial v2 estilo Roblox R15 joven adulto con vida constante, dedos articulados, ojeras y párpados."""
    studio.hands={}
    B = studio.box
    palette=("f39a56","1646cc","1b1220","ffd050","161d38")
    is_blue=rol in ("Blue","Mini")
    madre=rol in ("Madre","Joven")
    palette={"Madre":("eaa06c","954157","572632","ff9366","42304c"),"Joven":("f5ab69","e35449","462037","ffa434","573950"),"Vendedor":("af6950","126165","162039","22f4f9","181b3b"),"Rico":("d4874a","c17322","271734","ffcc39","44304a"),"Cliente":("b47850","434463","402838","9ba3c8","1f263e")}.get(rol,palette)
    skin, shirt, hair, accent, pants = palette
    white, black = "f8faff", "12101f"
    glow_eye = (1.0, -0.96, 0.85)
    neon_cyan = (0.30, -0.95, 1.0)

    breath = sin(t * 2.9 + phase)
    # Ciclo por distancia recorrida. Durante el apoyo, el pie retrocede
    # exactamente lo que avanza la cadera. El vuelo retorna en una curva suave.
    phase_step, weight, side, direction, sprint = gait or (0, 0, 0, 1, 0)
    phi = phase_step * 2 * pi
    sway = 0.049 * sin(phi) * weight * (1 - side)
    bob = weight * (0.055 + 0.035 * sprint) * cos(phi * 2)
    hip = (
        1.423 - getattr(studio, "squash", 0) + bob * (1 - side * 0.71) + 0.014 * breath
    )
    S = G @ M(sway, 0, 0)
    for i in ([] if getattr(studio,"bike",False) else [-1, 1]):
        u = (phase_step + (i + 1) * 0.25) % 1
        v = max(0, 2 * u - 1)
        reach = (
            (0.25 - u + v * v * (3 - 2 * v))
            * (1.44 - 0.7 * side + 0.4 * sprint)
            * weight
            * direction
        )
        lift = sin(pi * v) ** 2 * weight * (0.255 + 0.16 * sprint)
        # Dos huesos, rodilla orientada hacia delante incluso al salir de lado.
        wind = getattr(studio, "wind", 0)
        lift += wind * (0.21 + 0.156 * i * sin(6 * t))
        reach += wind * 0.4 * i * cos(t * 6)
        kick = getattr(studio, "kick", 0)
        if i == 1:
            reach += 0.86 * kick
            lift += 0.54 * kick
        elif kick:
            reach -= 0.34 * kick
        ankle = 0.119 + lift
        delta = hip - ankle
        forward = reach * (1 - side)
        lateral = reach * side - sway + 0.13 * wind * i
        dist = sqrt(delta**2 + forward**2 + lateral**2)
        bend = sqrt(max(0, 0.667**2 - (dist * 0.5) ** 2))
        angle = atan2(forward, delta)
        knee = (
            i * 0.25 + lateral / 2,
            (hip + ankle) / 2 + sin(angle) * bend,
            forward / 2 + cos(angle) * bend,
        )
        foot = (i * 0.25 + lateral, ankle, forward)
        for start, end in [((i * 0.25, hip, 0), knee), (knee, foot)]:
            x, y, z = start
            dx, dy, dz = [e - w for w, e in zip(start, end)]
            bone = S @ M(x, y, z, a=atan2(dx, -dy)) @ M(r=-atan2(dz, hypot(dx, dy)))
            B(0, -0.35, 0, 0.396, 0.743, 0.404, pants, g=bone, tex=3)
        B(i*.195,-.321,0,.064,.314,.332,"23315a",g=S@M(i*.25,hip,0))
        B(i*.193,-.224,.145,.069,.032,.072,"ffaf25",g=S@M(i*.25,hip,0))
        shoe = S @ M(*foot, r=lift * 0.7 * cos(v * pi))
        if i == 1:
            studio.shoe = shoe
        B(0, 0, 0.085, 0.43, 0.227, 0.705, shirt if is_blue else accent, g=shoe)
        B(0, -0.09, 0.085, 0.45, 0.078, 0.731, white, g=shoe)
        B(0, 0.098, 0.19, 0.33, 0.042, 0.12, white, g=shoe)
        B(0,.02,.345,.445,.14,.21,white,g=shoe)
        B(0,.09,-.126,.443,.178,.405,"103388",g=shoe)
        for k in range(3): B(0,.135,.07+k*.074,.26,.048,.029,white,g=shoe)
        B(0,-.057,.102,.449,.03,.68,"102441",g=shoe)
    twist = 0.157 * cos(phi) * weight * (1 - side)
    T_lean = lean + (0.075 + 0.14 * sprint) * weight * (1 - side) + 0.019 * breath
    T = S @ M(
        0,
        hip,
        0,
        r=T_lean,
        b=torso_yaw + twist + 0.03 * sin(t * 1.9 + phase),
        a=-sway * 0.86,
    )

    def A(*a, **kw):
        B(*a, g=T, **kw)

    chest_rel = 0.67
    neck_rel = 1.361

    A(0, chest_rel, 0, 1.12, 1.22, 0.62, shirt, rough=0.62, tex=3)
    A(
        0,
        chest_rel - 0.54,
        0,
        1.14,
        0.14,
        0.64,
        "1138a8" if is_blue else pants,
        rough=0.58,
        tex=3,
    )

    if is_blue:
        A(0, chest_rel - 0.34, 0.32, 0.62, 0.24, 0.06, "1448d6", rough=0.62, tex=3)
        A(0, chest_rel + 0.10, 0.33, 0.14, 0.36, 0.05, white, rough=0.25)
        A(-0.08, chest_rel + 0.22, 0.33, 0.14, 0.10, 0.05, white, rough=0.25)
        A(0, chest_rel - 0.05, 0.33, 0.28, 0.08, 0.05, white, rough=0.25)
        A(0, 0.65, 0.36, 0.49, 1.16, 0.08, "ffb400", tex=3)
        A(0, 1.16, -0.32, 1.28, 0.39, 0.64, "ffb300", tex=3)
        for j in [-1, 1]:
            A(0.267 * j, 0.65, 0.38, 0.047, 1.14, 0.055, white)
            A(0.124 * j, 0.685, 0.439, 0.061, 0.081, 0.06, "15142c")
            A(
                0.124 * j + getattr(studio, "wind", 0) * sin(t * 12) * 0.047,
                0.91,
                0.43,
                0.042,
                0.42,
                0.047,
                white,
            )
            B(
                0,
                0,
                0,
                0.61,
                0.17,
                0.2,
                "ffb500",
                g=T @ M(j * 0.252, 1.148, 0.367, a=j * 0.29),
            )
        A(0, neck_rel - 0.08, 0.0, 0.96, 0.20, 0.68, "ffb500", rough=0.60, tex=3)
        for i in [-1, 1]:
            A(i * 0.24, neck_rel - 0.22, 0.33, 0.045, 0.22, 0.04, white, rough=0.30)

    A(0,1.31,0,.45,.25,.43,skin)
    if not is_blue:
        if madre:
            A(0,.445,.324,.74,.87,.075,"ffcf98")
            A(0,.409,.375,.49,.25,.036,"db6850")
            for i in (-1,1):A(i*.333,1.016,.332,.072,.46,.064,"ffcf98")
            A(0,.96,.386,.106,.118,.053,"20cab3")
        else:
            A(0,.65,.319,.106,1.21,.04,accent)
            A(-.289,.87,.34,.269,.16,.043,"e9ecfa")
            A(-.289,.87,.371,.19,.049,.02,shirt)
            A(0,1.231,0,1.188,.24,.69,pants)
    else:
        for j in [-1,1]:
            B(0,0,0,.257,.052,.04,"09194e",g=T@M(.41*j,.356,.319,a=.82*j))
            A(j*.501,.697,.317,.024,1.01,.018,"256aff")
        A(.388,.885,.337,.192,.196,.039,"0c2158")
        A(.388,.885,.368,.112,.116,.032,(.13,-.97,1.23))
        A(.388,.885,.386,.057,.057,.021,"122f61")
        for j in range(4): A(-.302,.334+j*.149,.321,.028,.028,.035,"efbd64")
    # Brazos articulados + manos con 4 dedos separados y pulgar (estilo La isla)
    la, ra = arms
    if weight and side < 0.5:
        amp = (0.47 + 0.24 * sprint) * cos(phi) * weight
        la, ra = la + amp, ra - amp
    le, re = elbows
    le -= (0.16 + 0.48 * sprint) * weight * (1 - side)
    re -= (0.16 + 0.48 * sprint) * weight * (1 - side)
    idle_arm = 0.05 * sin(t * 2.5 + phase)
    for i, ang, elb in [(-1, la + idle_arm, le), (1, ra - idle_arm, re)]:
        U = T @ M(i * 0.74, chest_rel + 0.44, 0, r=ang, a=i * (0.09 + 0.02 * breath))
        B(0, -0.25, 0, 0.353, 0.59, 0.385, shirt, g=U, rough=0.62, tex=3)
        if is_blue:
            B(i * 0.125, -0.25, 0.192, 0.052, 0.49, 0.027, white, g=U)
            B(0, -0.396, 0, 0.364, 0.062, 0.394, white, g=U)
        F = U @ M(0, -0.556, 0, r=elb)
        if arm_curl and i == 1:
            F = F @ M(a=-arm_curl)
        B(
            0,
            -0.23,
            0,
            0.29,
            0.46,
            0.30,
            "1448d6" if is_blue else shirt,
            g=F,
            rough=0.62,
            tex=3,
        )
        B(0,-.365,0,.325,.117,.337,"0c206e" if is_blue else pants,g=F)
        B(0,-.324,0,.329,.027,.342,white,g=F)
        B(0,-.226,0,.314,.061,.32,"2058fa" if is_blue else shirt,g=F)
        if i==1 and is_blue:
            B(0,-.42,0,.334,.092,.328,"0d101f",g=F)
            B(0,-.422,.17,.147,.102,.038,(.06,-.84,1.4),g=F)
        studio.hands[i]=F@M(0,-.51,.02)
        # Palma + 4 dedos articulados + pulgar
        B(0, -0.45, 0.01, 0.25, 0.17, 0.18, skin, g=F, rough=0.44)
        for fi in range(4):
            fx = (fi - 1.5) * 0.062
            B(fx, -0.57, 0.03, 0.048, 0.13, 0.06, skin, g=F, rough=0.44)
        B(-i * 0.14, -0.46, 0.09, 0.075, 0.11, 0.07, skin, g=F, rough=0.44)

    studio.hands= getattr(studio,"hands",{})
    HG = T @ M(0, neck_rel + 0.49, 0, s=.886,a=.039*sin(t*2.4), r=tilt + 0.02 * sin(t * 2.2 + phase), b=yaw)

    studio.head=HG
    def H(*a, **kw):
        B(*a, g=HG, **kw)

    H(0, 0, 0, 1.04, 1.095, 1.02, skin, rough=0.42)
    H(0, 0.46, -0.06, 1.15, 0.26, 1.12, hair, rough=0.52)
    H(0, 0.06, -0.44, 1.14, 0.80, 0.26, hair, rough=0.52)
    for i in [-1, 1]:
        H(0.55 * i, -0.08, -0.02, 0.13, 0.24, 0.24, skin, rough=0.42)
        H(0.54 * i, 0.18, -0.05, 0.10, 0.44, 0.94, hair, rough=0.52)

    if is_blue:
        H(0, 0.672, -0.041, 1.25, 0.355, 1.15, "ec0818", tex=3)
        H(0, 0.844, -0.05, 1.09, 0.082, 1.01, "c70719", tex=3)
        H(0, 0.535, -0.68, 1.34, 0.094, 1.01, "d80d19", tex=3)
        H(0, 0.632, 0.532, 0.57, 0.243, 0.067, hair)
        H(0, 0.557, 0.58, 0.566, 0.097, 0.043, white)
        for j in range(-2, 3):
            H(j * 0.086, 0.557, 0.606, 0.032, 0.035, 0.018, "817688")
            B(
                0,
                0,
                0,
                0.208,
                0.18 + 0.09 * (j % 2),
                0.235,
                hair,
                g=HG
                @ M(
                    j * 0.215,
                    0.403 + 0.036 * sin(j * 8),
                    0.49,
                    r=-0.22 + getattr(studio, "wind", 0) * sin(t * 13 + j) * 0.45,
                    a=-0.19 + 0.18 * sin(j),
                ),
            )
        for j in [-1, 1]:
            H(j * 0.513, 0.16, 0.291, 0.131, 0.37, 0.24, hair)
    if is_blue:
        for j in (-1, 1):
            H(j * 0.58, 0.7, 0.17, 0.026, 0.017, 0.72, "ff5643")
            H(j * 0.55, 0.61, 0.503, 0.018, 0.14, 0.04, "ff4928")
            H(j * 0.525, 0.287, 0.415, 0.147, 0.23, 0.166, hair, tex=3)
    if madre:
        H(0,-.16,-.49,1.23,1.39,.45,hair)
        H(0,.53,0,1.19,.3,1.121,hair)
        H(-.29,.655,-.398,.59,.532,.55,hair,s=1)
        for side in (-1,1):
            H(side*.542,-.15,.246,.136,1.12,.43,hair)
            H(side*.571,-.31,.452,.084,.124,.051,"ffcf52")
            if rol=="Madre":H(side*.55,.17,.48,.027,.433,.044,"bb917d")
        for j in range(6):
            B(0,0,0,.229,.235+.09*sin(j*1.3),.163,hair,g=HG@M(.453-.185*j,.397,.52,a=.356))
    elif not is_blue:
        for j in range(5):
            B(0,0,0,.225,.212+.099*sin(j*2),.26,hair,g=HG@M(.44-.222*j,.468,.43,a=-.25))
        if rol=="Vendedor":
            H(0,-.42,.455,.94,.224,.145,hair)
            for i in [-1,1]:
                H(i*.457,-.27,.478,.118,.417,.104,hair)
                H(i*.329,.464,.57,.036,.181,.03,"d8e9ff")
                for j in (-1,1):
                    H(i*.236,j*.153-.017,.616,.385,.034,.035,"10223b")
                    H(i*.236+.174*j,-.015,.616,.031,.319,.039,"10223b")
            H(0,0,.615,.116,.032,.033,accent)
        if rol=="Rico":H(0,.672,-.045,1.19,.31,1.161,"191931")
    else:
        H(0,.885,-.036,.152,.045,.137,"ae0a1a")
        for i in [-1,1]:
            H(i*.616,-.08,.001,.014,.131,.133,"c56039")
            H(.36*i,.667,.53,.017,.305,.023,"ff3744")
            H(.394*i,.672,.53,.009,.305,.023,"b30418")
            for j in range(4):
                B(0,0,0,.175,.25+.061*sin(j*2),.183,hair,g=HG@M(i*.518,.038+.055*j,-.462+.166*j,r=.24))
        for j in range(4):
            B(0,0,0,.144,.23+.053*(j%2),.123,"231727",g=HG@M(.38-j*.223,.377+.061*sin(j*4),.559,a=-.34-.088*j))
    auto_blink = 1.0 - exp(
        -(((t - (1.2 + phase + 3.3 * round((t - 1.2 - phase) / 3.3))) / 0.06) ** 2)
    )
    if madre and 112<t<113.82:blink=min(1,max(0,(t-113.3)*3))
    eff_blink = max(0.0, min(blink, auto_blink) * (1.0 - shut))
    lift=max(0,-mood)
    for i in [-1,1]:
        x=.228*i
        v=eff_blink
        if v>.08:
            H(x,-.018,.518,.284,.239*v,.031,white)
            ex=x+.047*look-i*.014
            H(ex,-.023,.539,.158,.224*v,.023,"623120")
            H(ex,-.011,.555,.131,.192*v,.014,"271420")
            H(ex,-.002,.566,.103,.159*v,.012,"120e1c")
            H(ex-.033,.036*v,.58,.043,.049*v,.02,glow_eye)
            H(ex+.036,-.074*v,.575,.021,.018*v,.01,"de8f51")
        B(0,0,0,.297,.023,.028,black,g=HG@M(x,-.02+.113*v,.568,a=i*(.055-.113*lift)))
        B(0,0,0,.302,.061,.042,hair,g=HG@M(x,.162+.052*lift+.014*i,.558,a=i*((.02+.02*mood-.34*lift) if madre and t>97.55 else .17+.12*mood-.55*lift)))
        H(x,-.149,.52,.211,.012,.016,"ac5036")
        for j in range(3):
            H(i*(.307+.038*j),-.198+.016*sin(j*8),.517,.013,.015,.011,"b3563c")
    H(0,-.136,.531,.08,.075,.071,"eb8742")
    h,w=viseme_from_char(viseme) if viseme else (.019+.059*max(0,mood)+.023*lift,.33+.115*mood)
    for j in range(-13,14):
        u=j/13.2
        x=w*u/2
        y=-.302+.065*mood*u*u-.17*h+.019*u*(1-lift)
        d=h*sqrt(max(0,1-u*u))
        H(x,y,.521,w/25,d+.007,.021,"401326")
        if h>.059 and mood>0 and abs(u)<.86:H(x,y+.178*d,.535,w/25,.43*d,.014,white)
        if h>.125 and abs(u)<.54:H(x,y-.26*d,.538,w/25,.24*d,.01,"fb6170")
    if sweat:
        H(.265,-.161-.29*((t*.7)%1),.531,.042,.132,.044,"9aeaff",1)

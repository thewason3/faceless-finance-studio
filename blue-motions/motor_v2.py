"""Motor 3D v2 ('Cinema-Toy Engine') para BLUE-MOTIONS — 100 % local (ModernGL + GLSL PBR).

Mejoras sobre el motor v1 (sin necesidad de GPU externa ni RunPod):
- Geometría biselada (beveled box) y esferas suaves que capturan brillo especular real.
- Shading PBR (GGX specular, roughness/metallic por material, sombras PCF 3x3, rim light).
- Texturas procedurales en shader (0=mate suave, 1=baldosa brillante con juntas, 2=madera,
  3=tela tejida, 4=metal/vidrio brillante, 5=helado/orgánico granulado).
- Tone mapping ACES Filmic + Bloom cinematográfico + Profundidad de campo (DoF) por Z-buffer.
- Rig articulado v2 con codos, rodillas, squash & stretch y boca por visemas (A/E/I/O/U/MBP).
- Masterización de audio a -14 LUFS integrados con ducking automático bajo la voz.
"""

from functools import lru_cache
from math import cos, sin, pi, sqrt, exp
import moderngl as m
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)

I = np.eye(4)


def M(x=0.0, y=0.0, z=0.0, s=1.0, r=0.0, b=0.0, a=0.0, sx=1.0, sy=1.0, sz=1.0):
    A = I.copy()
    A[:3, 3] = x, y, z
    A[:3, 0] *= s * sx
    A[:3, 1] *= s * sy
    A[:3, 2] *= s * sz
    for i, j, d in [(0, 2, b), (1, 2, r), (0, 1, a)]:
        if d:
            A[:, [i, j]] = A[:, [i, j]] @ [[cos(d), -sin(d)], [sin(d), cos(d)]]
    return A


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-8 else np.array([0.0, 1.0, 0.0])


def sat(x):
    return min(1.0, max(float(x), 0.0))


@lru_cache(None)
def color(k):
    return [int(k[i : i + 2], 16) / 255.0 for i in (0, 2, 4)] if isinstance(k, str) else list(k)


def _beveled_cube_mesh(bevel=0.08):
    """Genera un cubo biselado (superficie suave en aristas) centrado en [-0.5, 0.5]^3."""
    # Usamos una superelipsoide/cubo suavizado por subdivisión 4x4 por cara para biseles limpios
    n = 4
    pts = []
    # 6 caras
    faces = [
        (np.array([0, 0, 1]), np.array([1, 0, 0]), np.array([0, 1, 0])),
        (np.array([0, 0, -1]), np.array([-1, 0, 0]), np.array([0, 1, 0])),
        (np.array([1, 0, 0]), np.array([0, 0, -1]), np.array([0, 1, 0])),
        (np.array([-1, 0, 0]), np.array([0, 0, 1]), np.array([0, 1, 0])),
        (np.array([0, 1, 0]), np.array([1, 0, 0]), np.array([0, 0, -1])),
        (np.array([0, -1, 0]), np.array([1, 0, 0]), np.array([0, 0, 1])),
    ]
    h = 0.5 - bevel

    def eval_pt(p):
        # Proyección a cubo biselado exacto (clamped inner box + sphere normal)
        c = np.clip(p, -h, h)
        d = p - c
        dn = np.linalg.norm(d)
        if dn > 1e-6:
            nor = d / dn
            pos = c + nor * bevel
        else:
            # Interior plano de la cara
            ax = np.argmax(np.abs(p))
            nor = np.zeros(3)
            nor[ax] = np.sign(p[ax])
            pos = p
        return pos, nor

    grid_coords = [-0.5, -h, 0.0, h, 0.5]
    for fn, fu, fv in faces:
        for i in range(n):
            for j in range(n):
                u0, u1 = grid_coords[i], grid_coords[i + 1]
                v0, v1 = grid_coords[j], grid_coords[j + 1]
                quad = [
                    fn * 0.5 + fu * u0 + fv * v0,
                    fn * 0.5 + fu * u1 + fv * v0,
                    fn * 0.5 + fu * u1 + fv * v1,
                    fn * 0.5 + fu * u0 + fv * v1,
                ]
                for idx in (0, 1, 2, 2, 3, 0):
                    pos, nor = eval_pt(quad[idx])
                    pts.append((*pos, *nor))
    return np.array(pts, dtype="f4")


def _sphere_mesh(seg_u=20, seg_v=14):
    pts = []
    for i in range(seg_u):
        for j in range(seg_v):
            for h, k in [(0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0)]:
                u = (i + h) * 2 * pi / seg_u
                v = (j + k - seg_v / 2) * pi / seg_v
                b = [cos(u) * cos(v), sin(v), sin(u) * cos(v)]
                pts.append((b[0] * 0.5, b[1] * 0.5, b[2] * 0.5, b[0], b[1], b[2]))
    return np.array(pts, dtype="f4")


VERT_SHADER = """#version 330
in vec3 pos, nor, col;
in vec3 matp; // x=roughness, y=metallic, z=tex_id
in mat4 model;
uniform mat4 vp;
uniform bool shadow;
out vec3 N, C, P, Q, MP;
out vec3 light;
void main() {
    P = (model * vec4(pos, 1.0)).xyz;
    light = vec3((P.x + 0.45 * P.y) / 18.0, (P.z - 0.40 * P.y) / 18.0, -P.y / 30.0);
    gl_Position = shadow ? vec4(light, 1.0) : vp * vec4(P, 1.0);
    N = mat3(normalize(model[0].xyz), normalize(model[1].xyz), normalize(model[2].xyz)) * nor;
    Q = pos;
    C = col;
    MP = matp;
}
"""

FRAG_SHADER = """#version 330
in vec3 N, C, P, Q, MP, light;
uniform vec3 eye;
uniform vec3 sky_bot;
uniform vec3 sky_top;
uniform vec3 fog_col;
uniform sampler2DShadow depth;
out vec4 o;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec3 aces(vec3 x) {
    const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

void main() {
    vec3 v = normalize(eye - P);
    vec3 n = normalize(N);
    vec3 L = normalize(vec3(-0.45, 1.0, 0.40));
    vec3 L2 = normalize(vec3(0.65, 0.35, -0.55)); // contra-luz cálida (rim)
    float ndl = max(0.0, dot(n, L));
    float ndv = max(0.001, abs(dot(n, v)));

    vec3 rgb;
    if (C.r < 0.0) {
        // Cielo degradado cinematográfico con disco solar cálido
        rgb = mix(sky_bot, sky_top, smoothstep(-0.18, 0.55, -v.y));
        rgb += vec3(0.62, 0.40, 0.22) * exp(-4.0 * length(v + normalize(vec3(-0.35, 0.22, -1.0))));
    } else if (C.g < 0.0) {
        // Emisivo brillante (se realza con Bloom)
        rgb = abs(C) * 1.35;
    } else {
        // Sombras suaves PCF 3x3
        vec3 uv = light * 0.5 + 0.5;
        float vis = 1.0;
        if (max(abs(light.x), abs(light.y)) < 0.995 && light.z < 1.0 && light.z > -1.0) {
            uv.z -= 0.00055 + 0.00065 * (1.0 - ndl);
            float sum = 0.0;
            for (int ix = -1; ix <= 1; ix++) {
                for (int iy = -1; iy <= 1; iy++) {
                    sum += texture(depth, uv + vec3(float(ix) * 0.00065, float(iy) * 0.00065, 0.0));
                }
            }
            vis = sum / 9.0;
        }

        // Textura procedural sutil por material (tex_id = MP.z)
        vec3 base = pow(C, vec3(2.2)); // a espacio lineal
        float rough = clamp(MP.x, 0.08, 0.98);
        float metal = clamp(MP.y, 0.0, 1.0);
        int tid = int(MP.z + 0.5);

        if (tid == 1) {
            // Baldosa brillante con junta fina
            vec2 g = abs(fract(P.xz / 1.6 + 0.5) - 0.5);
            float grout = smoothstep(0.47, 0.495, max(g.x, g.y));
            base = mix(base, base * 0.65, grout);
            rough = mix(0.22, 0.75, grout);
        } else if (tid == 2) {
            // Veta de madera cálida
            float grain = sin(P.x * 14.0 + sin(P.z * 5.0 + P.y * 4.0) * 1.4) * 0.5 + 0.5;
            base *= 0.88 + 0.20 * grain;
        } else if (tid == 3) {
            // Tela tejida suave (ropa de personajes)
            float weave = sin(Q.x * 90.0) * sin(Q.y * 90.0) * 0.5 + 0.5;
            base *= 0.94 + 0.09 * weave;
        } else if (tid == 4) {
            // Metal / vidrio pulido
            rough = 0.14;
            metal = 0.55;
        } else if (tid == 5) {
            // Helado / orgánico con micro-textura cremosa
            float speck = hash21(floor(P.xy * 26.0 + P.z * 17.0));
            base *= 0.93 + 0.14 * speck;
        }

        // Iluminación PBR simplificada (GGX specular + Fresnel + Hemispheric IBL)
        vec3 H = normalize(v + L);
        float ndh = max(0.0, dot(n, H));
        float a = rough * rough;
        float a2 = a * a;
        float denom = (ndh * ndh * (a2 - 1.0) + 1.0);
        float D = a2 / (3.14159 * denom * denom + 0.0001);
        vec3 F0 = mix(vec3(0.04), base, metal);
        vec3 F = F0 + (1.0 - F0) * pow(1.0 - ndv, 5.0);
        vec3 spec = D * F * 0.28 * vis * ndl;

        // Luz ambiente hemisférica (cielo arriba, rebote cálido abajo) + AO de altura
        vec3 hemi = mix(vec3(0.48, 0.38, 0.34), vec3(0.55, 0.64, 0.82), n.y * 0.5 + 0.5);
        float ground_ao = smoothstep(-0.15, 0.65, P.y) * 0.22 + 0.78;
        vec3 diff = base * (1.0 - metal) * (hemi * 0.78 * ground_ao + vis * ndl * vec3(1.18, 1.05, 0.88));

        // Rim light cálida para separar personajes del fondo
        float rim = pow(1.0 - ndv, 3.0) * max(0.2, dot(n, L2) * 0.5 + 0.5);
        rgb = diff + spec + rim * vec3(0.32, 0.22, 0.16) * (1.0 - rough * 0.4);

        // Niebla atmosférica suave por distancia
        rgb = mix(rgb, pow(fog_col, vec3(2.2)), smoothstep(14.0, 56.0, distance(eye, P)) * 0.55);
    }

    // ACES Filmic Tone Mapping + Gamma sRGB + viñeta sutil
    rgb = aces(rgb * 1.05);
    rgb = pow(rgb, vec3(1.0 / 2.2));
    vec2 a = gl_FragCoord.xy / vec2(SIZE) - 0.5;
    o = vec4(rgb * (1.0 - 0.32 * dot(a, a)), 1.0);
}
"""


class StudioV2:
    """Motor 3D PBR v2 con post-procesado Bloom + DoF y renderizado 100% local."""

    def __init__(self, width=1080, height=1920, sky_bot=(1.0, 0.73, 0.54), sky_top=(0.31, 0.29, 0.68), fog=(0.96, 0.78, 0.72)):
        self.W, self.H = width, height
        self.ctx = m.create_standalone_context(backend="egl")
        self.color_tex = self.ctx.texture((width, height), 3)
        self.z_tex = self.ctx.depth_texture((width, height))
        self.fbo = self.ctx.framebuffer(color_attachments=[self.color_tex], depth_attachment=self.z_tex)
        self.ctx.enable(m.DEPTH_TEST)

        self.prog = self.ctx.program(
            vertex_shader=VERT_SHADER,
            fragment_shader=FRAG_SHADER.replace("SIZE", f"{width}.,{height}."),
        )
        self.prog["sky_bot"].value = sky_bot
        self.prog["sky_top"].value = sky_top
        self.prog["fog_col"].value = fog

        D = 1536 if width > 400 else 768
        self.shadow_tex = self.ctx.depth_texture((D, D))
        self.shadow_tex.repeat_x = self.shadow_tex.repeat_y = False
        self.shadow_fbo = self.ctx.framebuffer(depth_attachment=self.shadow_tex)

        self.meshes = [
            self._make_vao(_beveled_cube_mesh(0.085)),
            self._make_vao(_sphere_mesh(20, 14)),
        ]
        self.objs = [[], []]
        self.near, self.far = 0.04, 120.0

    def _make_vao(self, verts):
        # 16f model + 3f col + 3f matp = 22 floats = 88 bytes por instancia
        buf = self.ctx.buffer(reserve=88 * 24000)
        return buf, self.ctx.vertex_array(
            self.prog,
            [
                (self.ctx.buffer(verts.tobytes()), "3f 3f", "pos", "nor"),
                (buf, "16f 3f 3f /i", "model", "col", "matp"),
            ],
        )

    def clear(self):
        self.objs = [[], []]

    def set_sky(self, sky_bot, sky_top, fog):
        self.prog["sky_bot"].value = sky_bot
        self.prog["sky_top"].value = sky_top
        self.prog["fog_col"].value = fog

    def box(self, x, y, z, l, h, d, k, s=0, g=I, rough=0.45, metal=0.0, tex=0):
        A = g.copy()
        A[:, 3] = g @ [x, y, z, 1.0]
        A[:3, :3] *= [float(l), float(h), float(d)]
        self.objs[s].append((*A.T.flat, *color(k), float(rough), float(metal), float(tex)))

    def cam(self, e, target, zoom=1.65, roll=0.0):
        z = unit(np.subtract(e, target))
        x = unit(np.cross([0.0, 1.0, 0.0], z))
        y = np.cross(z, x)
        R = np.array([x * cos(roll) + y * sin(roll), y * cos(roll) - x * sin(roll), z])
        v = I.copy()
        v[:3, :3] = R
        v[:3, 3] = -R @ e
        n, f = self.near, self.far
        proj = np.array(
            [
                [zoom * self.H / self.W, 0, 0, 0],
                [0, zoom, 0, 0],
                [0, 0, -(f + n) / (f - n), -2 * f * n / (f - n)],
                [0, 0, -1, 0],
            ],
            "f4",
        )
        self.prog["vp"].write(proj.dot(v.astype("f4")).T.copy())
        self.prog["eye"].value = tuple(e)

    def draw(self, focus_dist=None, dof_strength=0.0, bloom=0.22):
        # 1. Mapa de sombras
        self.shadow_fbo.use()
        self.shadow_fbo.clear()
        self.prog["shadow"].value = True
        for (buf, vao), rows in zip(self.meshes, self.objs):
            if rows:
                buf.write(np.asarray(rows, "f4").tobytes())
                vao.render(instances=len(rows))

        # 2. Paso principal PBR
        self.fbo.use()
        self.fbo.clear()
        self.shadow_tex.use(0)
        self.prog["shadow"].value = False
        for (buf, vao), rows in zip(self.meshes, self.objs):
            if rows:
                vao.render(instances=len(rows))

        raw = np.frombuffer(self.color_tex.read(), dtype=np.uint8).reshape(self.H, self.W, 3)[::-1].copy()

        # 3. Profundidad de campo (DoF) usando Z-buffer real (blur a media resolución: 4x más rápido, idéntico visualmente)
        if focus_dist is not None and dof_strength > 0.01:
            z_ndc = np.frombuffer(self.z_tex.read(), dtype=np.float32).reshape(self.H, self.W)[::-1] * 2.0 - 1.0
            n, f = self.near, self.far
            z_lin = (2.0 * n * f) / np.maximum(1e-4, f + n - z_ndc * (f - n))
            blur_mask = np.clip((np.abs(z_lin - focus_dist) - 1.8) / 7.0, 0.0, 1.0) * dof_strength
            half = cv2.resize(raw, (self.W // 2, self.H // 2), interpolation=cv2.INTER_AREA)
            k = max(3, int(round(self.W * 0.009)) | 1)
            blurred = cv2.resize(cv2.GaussianBlur(half, (k, k), 0), (self.W, self.H), interpolation=cv2.INTER_LINEAR)
            raw = (raw * (1.0 - blur_mask[..., None]) + blurred * blur_mask[..., None]).astype(np.uint8)

        # 4. Bloom cinematográfico en luces altas y emisivos
        if bloom > 0.01:
            small = cv2.resize(raw, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
            bright = np.clip(small - 210.0, 0.0, 45.0) * (255.0 / 45.0)
            glow_img = cv2.GaussianBlur(bright, (0, 0), max(3.0, self.W * 0.012))
            glow_full = cv2.resize(glow_img, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
            raw = np.clip(raw.astype(np.float32) + glow_full * bloom, 0, 255).astype(np.uint8)

        return Image.fromarray(raw, "RGB")


def viseme_from_char(ch):
    """Mapea un carácter español a forma de boca (altura, anchura) para lip-sync por fonemas."""
    ch = ch.lower()
    if ch in "aá":
        return (0.24, 0.44)
    if ch in "eéií":
        return (0.14, 0.50)
    if ch in "oóuú":
        return (0.21, 0.27)
    if ch in "mbp":
        return (0.015, 0.36)
    if ch in "fv":
        return (0.05, 0.42)
    if ch.isalpha():
        return (0.11, 0.40)
    return (0.025, 0.36)


def master_audio_lufs(track, voice, rate=44100, target_lufs=-14.0):
    """Mezcla con ducking automático bajo la voz y normalización aproximada a -14 LUFS / -1 dBTP."""
    v = voice.astype(np.float64) / 32768.0
    v_rms = max(1e-6, np.sqrt(np.mean(v**2)))
    v = v / v_rms * 0.22

    # Envolvente de voz para ducking suave de la música (-4.5 dB cuando habla BLUE)
    env = np.zeros(len(track), dtype=np.float64)
    n_v = min(len(v), len(track))
    win = int(rate * 0.06)
    v_abs = np.abs(v[:n_v])
    kernel = np.ones(win) / win
    env[:n_v] = np.convolve(v_abs, kernel, mode="same")
    duck = 1.0 - 0.42 * np.clip(env / 0.14, 0.0, 1.0)

    mixed = track * duck[:, None]
    mixed[:n_v] += v[:n_v, None]

    # Ganancia hacia -14 LUFS aproximado por RMS + limitador suave tanh a -1 dBTP (0.89)
    rms = max(1e-6, np.sqrt(np.mean(mixed**2)))
    target_rms = 10 ** (target_lufs / 20.0)
    gain = min(3.2, target_rms / rms)
    mixed = np.tanh(mixed * gain * 1.15) / np.tanh(1.15) * 0.89
    return np.int16(np.clip(mixed, -0.95, 0.95) * 32767)


def elastic_pop(u):
    """Curva elástica con overshoot para entradas de etiquetas, saltos y gestos."""
    u = sat(u)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return 1.0 + 0.32 * sin(u * pi * 2.5) * exp(-4.2 * u)


def whip_pan_blur(im, amount, vertical=False):
    """Aplica desenfoque direccional real (whip-pan) en transiciones rápidas de cámara."""
    if amount <= 0.02:
        return im
    arr = np.asarray(im)
    k = max(3, int(round(im.width * 0.055 * amount)) | 1)
    kernel = np.zeros((k, k), dtype=np.float32)
    if vertical:
        kernel[:, k // 2] = 1.0 / k
    else:
        kernel[k // 2, :] = 1.0 / k
    blurred = cv2.filter2D(arr, -1, kernel)
    return Image.fromarray(blurred, "RGB")


def zoom_blur(im, amount):
    """Aplica desenfoque radial de velocidad (zoom-blur) para saltos rápidos de escena."""
    if amount <= 0.02:
        return im
    arr = np.asarray(im, dtype=np.float32)
    h, w = arr.shape[:2]
    acc = arr.copy()
    steps = 4
    for s in range(1, steps + 1):
        scale = 1.0 + amount * 0.06 * s
        nw, nh = int(w * scale), int(h * scale)
        z = cv2.resize(arr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x0, y0 = (nw - w) // 2, (nh - h) // 2
        acc += z[y0 : y0 + h, x0 : x0 + w]
    return Image.fromarray(np.clip(acc / (steps + 1), 0, 255).astype(np.uint8), "RGB")


# Paleta oficial BLUE v2 (joven adulto estilo Roblox moderno, ropa azul)
# (piel, ropa_principal, cabello, acento/gorra, pantalon)
BLUE_V2_PALETTE = ("f5a46b", "1a5cff", "171324", "00c8ff", "1d2438")


def draw_character_v2(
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
):
    """Rig oficial v2 estilo Roblox R15 joven adulto con vida constante, dedos articulados, ojeras y párpados."""
    B = studio.box
    skin, shirt, hair, accent, pants = palette
    white, black = "f8faff", "12101f"
    glow_eye = (1.0, -0.96, 0.85)
    neon_cyan = (0.30, -0.95, 1.0)

    breath = sin(t * 2.9 + phase)
    walk_bob = 0.085 * abs(run) if not sitting else 0.0
    dyn_stretch = stretch * (1.0 + 0.014 * breath)
    inv = 1.0 / sqrt(max(0.65, dyn_stretch))
    S = G @ M(0, walk_bob, 0, sx=inv, sy=dyn_stretch, sz=inv)

    hip = 1.32
    for i in [-1, 1]:
        if sitting:
            L1 = S @ M(i * 0.28, hip, 0, r=-1.45, b=i * 0.18)
            B(0, -0.32, 0, 0.42, 0.64, 0.44, pants, g=L1, rough=0.65, tex=3)
            L2 = L1 @ M(0, -0.60, 0, r=0.45)
            B(0, -0.30, 0, 0.40, 0.60, 0.42, pants, g=L2, rough=0.65, tex=3)
            B(0, -0.60, 0.08, 0.43, 0.23, 0.70, shirt if is_blue else accent, g=L2, rough=0.32)
            B(0, -0.69, 0.08, 0.44, 0.08, 0.72, white, g=L2, rough=0.25)
        else:
            leg_ang = run * i
            knee_ang = max(0.08, -leg_ang * 0.85) if abs(run) > 0.05 else 0.04
            L1 = S @ M(i * 0.25, hip, 0, r=leg_ang)
            B(0, -0.32, 0, 0.42, 0.64, 0.44, pants, g=L1, rough=0.65, tex=3)
            L2 = L1 @ M(0, -0.62, 0, r=knee_ang)
            B(0, -0.31, 0, 0.40, 0.60, 0.42, pants, g=L2, rough=0.65, tex=3)
            B(0, -0.62, 0.08, 0.43, 0.23, 0.70, shirt if is_blue else accent, g=L2, rough=0.32)
            B(0, -0.71, 0.08, 0.44, 0.08, 0.72, white, g=L2, rough=0.25)

    T_lean = lean + (0.10 * abs(run) if not sitting else 0.0) + 0.015 * breath
    T = S @ M(0, hip, 0, r=T_lean, b=torso_yaw + 0.03 * sin(t * 1.9 + phase))

    def A(*a, **kw):
        B(*a, g=T, **kw)

    chest_rel = 0.64
    neck_rel = 1.26

    A(0, chest_rel, 0, 1.12, 1.22, 0.62, shirt, rough=0.62, tex=3)
    A(0, chest_rel - 0.54, 0, 1.14, 0.14, 0.64, "1138a8" if is_blue else pants, rough=0.58, tex=3)

    if is_blue:
        A(0, chest_rel - 0.34, 0.32, 0.62, 0.24, 0.06, "1448d6", rough=0.62, tex=3)
        A(0, chest_rel + 0.10, 0.33, 0.14, 0.36, 0.05, white, rough=0.25)
        A(-0.08, chest_rel + 0.22, 0.33, 0.14, 0.10, 0.05, white, rough=0.25)
        A(0, chest_rel - 0.05, 0.33, 0.28, 0.08, 0.05, white, rough=0.25)
        A(0, neck_rel - 0.08, 0.0, 0.96, 0.20, 0.68, "1244c7", rough=0.60, tex=3)
        for i in [-1, 1]:
            A(i * 0.24, neck_rel - 0.22, 0.33, 0.045, 0.22, 0.04, white, rough=0.30)

    # Brazos articulados + manos con 4 dedos separados y pulgar (estilo La isla)
    la, ra = arms
    le, re = elbows
    idle_arm = 0.05 * sin(t * 2.5 + phase)
    for i, ang, elb in [(-1, la + idle_arm, le), (1, ra - idle_arm, re)]:
        U = T @ M(i * 0.74, chest_rel + 0.44, 0, r=ang, a=i * (0.09 + 0.02 * breath))
        B(0, -0.25, 0, 0.32, 0.52, 0.34, shirt, g=U, rough=0.62, tex=3)
        F = U @ M(0, -0.49, 0, r=elb)
        B(0, -0.23, 0, 0.29, 0.46, 0.30, "1448d6" if is_blue else shirt, g=F, rough=0.62, tex=3)
        # Palma + 4 dedos articulados + pulgar
        B(0, -0.45, 0.01, 0.25, 0.17, 0.18, skin, g=F, rough=0.44)
        for fi in range(4):
            fx = (fi - 1.5) * 0.062
            B(fx, -0.57, 0.03, 0.048, 0.13, 0.06, skin, g=F, rough=0.44)
        B(-i * 0.14, -0.46, 0.09, 0.075, 0.11, 0.07, skin, g=F, rough=0.44)

    HG = T @ M(0, neck_rel + 0.56, 0, r=tilt + 0.02 * sin(t * 2.2 + phase), b=yaw)

    def H(*a, **kw):
        B(*a, g=HG, **kw)

    H(0, 0, 0, 1.06, 1.04, 1.02, skin, rough=0.42)
    H(0, 0.46, -0.06, 1.15, 0.26, 1.12, hair, rough=0.52)
    H(0, 0.06, -0.44, 1.14, 0.80, 0.26, hair, rough=0.52)
    for i in [-1, 1]:
        H(0.55 * i, -0.08, -0.02, 0.13, 0.24, 0.24, skin, rough=0.42)
        H(0.54 * i, 0.18, -0.05, 0.10, 0.44, 0.94, hair, rough=0.52)

    if is_blue:
        H(0, 0.65, 0, 1.18, 0.26, 1.10, shirt, rough=0.46, tex=3)
        H(-0.04, 0.55, -0.28, 1.32, 0.10, 1.50, "1138a8", rough=0.42, tex=3)
        H(0, 0.67, 0.56, 0.34, 0.11, 0.04, accent, rough=0.22)
        for i in range(5):
            H((i - 2) * 0.21, 0.39 + 0.04 * sin(i * 7), 0.48, 0.22, 0.18, 0.16, hair, rough=0.50)

    auto_blink = 1.0 - exp(-(((t - (1.2 + phase + 3.3 * round((t - 1.2 - phase) / 3.3))) / 0.06) ** 2))
    eff_blink = max(0.0, min(blink, auto_blink) * (1.0 - shut))
    lift = max(0.0, -mood)
    for i in [-1, 1]:
        if eff_blink > 0.15:
            H(i * 0.24, -0.02, 0.51, 0.28, 0.30 * eff_blink * (1 + 0.12 * lift), 0.10, white, 1, rough=0.10)
            ex = i * 0.23 + 0.055 * look
            H(ex, -0.02, 0.56, 0.155, 0.23 * eff_blink, 0.08, black, 1, rough=0.06)
            H(ex - 0.024, 0.03 * eff_blink, 0.60, 0.060, 0.065 * eff_blink, 0.03, glow_eye, 1)
        else:
            H(i * 0.24, -0.04, 0.52, 0.28, 0.045, 0.05, black)
        # Ojeras visibles cuando tired > 0 (4 días sin dormir)
        if tired > 0.1:
            H(i * 0.24, -0.17, 0.518, 0.26, 0.065 * tired, 0.025, "634c75", rough=0.7)
        B(0, 0, 0, 0.30, 0.058, 0.048, hair, g=HG @ M(0.24 * i, 0.17 + 0.06 * lift - 0.06 * shut, 0.57, a=i * (-0.16 * mood + 0.15 * lift)), rough=0.5)
        H(0.39 * i, -0.20, 0.51, 0.14, 0.045, 0.02, "e6725c", rough=0.6)

    if viseme is not None:
        h, w = viseme_from_char(viseme)
    else:
        h = 0.026 + 0.14 * lift + 0.048 * max(mood, 0.0)
        w = 0.32 + 0.11 * mood
    for j in range(-9, 10):
        u = j / 9.3
        x = w * u / 2
        y = -0.28 + 0.06 * mood * u * u - 0.22 * h
        d = h * sqrt(max(0.0, 1 - u * u))
        H(x, y, 0.525, w / 18, d + 0.005, 0.022, "2e0d22", rough=0.4)
        if h > 0.072 and abs(u) < 0.8:
            H(x, y + 0.28 * d, 0.542, w / 18, 0.24 * d, 0.012, white, rough=0.14)
        if h > 0.12 and abs(u) < 0.62:
            H(x, y - 0.28 * d, 0.541, w / 18, 0.24 * d, 0.012, "f25c7a", rough=0.25)

    if sweat:
        H(0.46, 0.12 - 0.34 * ((t * 1.6 + phase) % 1), 0.56, 0.09, 0.16, 0.08, neon_cyan, 1)


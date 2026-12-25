"""Palco isométrico. Mundo em metros, câmera ortográfica; render OpenGL fora de tela."""

import math
import os
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

os.environ.setdefault("EGL_PLATFORM", "surfaceless")
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE / "arte" / "Lato-Heavy.ttf"


def clamp(x):
    return max(0, min(1, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def color(s):
    return tuple(int(s[i : i + 2], 16) / 255 for i in (0, 2, 4))


def unit(v):
    return v / np.linalg.norm(v)


def trans(p=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0)):
    x, y, z = rot
    a, b, c = map(math.cos, rot)
    d, e, f = map(math.sin, rot)
    m = np.eye(4, dtype="f4")
    m[:3, :3] = (
        np.array(
            [
                [b * c, d * e * c - a * f, a * e * c + d * f],
                [b * f, d * e * f + a * c, a * e * f - d * c],
                [-e, d * b, a * b],
            ]
        )
        * scale
    )
    m[:3, 3] = p
    return m


GLTF_PARA_MUNDO = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], "f4")


def shapes():
    v = []
    out = {}

    def tri(a, b, c, n=None):
        no = unit(np.cross(np.subtract(b, a), np.subtract(c, a))) if n is None else n
        for p in (a, b, c):
            v.append((*p, *no))

    def poly(p):
        for i in range(1, len(p) - 1):
            tri(p[0], p[i], p[i + 1])

    for axis in range(3):
        for sign in (-1, 1):
            e = np.eye(3)
            a = e[(axis + 1) % 3]
            b = e[(axis + 2) % 3] * sign
            n = e[axis] * sign
            # Cria faces e biséis nos cantos de cada adereço.
            grid = [-0.5, -0.465, 0.465, 0.5]
            for i in range(3):
                for j in range(3):
                    quad = []
                    for u, w in [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]:
                        p = n * 0.5 + grid[u] * a + grid[w] * b
                        core = np.clip(p, -0.465, 0.465)
                        quad.append(core + unit(p - core) * 0.035)
                    poly(quad)
    out["box"] = v
    v = []
    for name, top, sides in [("cyl", 0.5, 20), ("cone", 0.13, 16), ("oct", 0.5, 8)]:
        for i in range(sides):
            a, b = math.tau * i / sides, math.tau * (i + 1) / sides
            p, q = (0.5 * math.cos(a), 0.5 * math.sin(a), -0.5), (0.5 * math.cos(b), 0.5 * math.sin(b), -0.5)
            r, s = (top * math.cos(b), top * math.sin(b), 0.5), (top * math.cos(a), top * math.sin(a), 0.5)
            poly([p, q, r, s])
            tri((0, 0, 0.5), s, r)
            tri((0, 0, -0.5), q, p)
        out[name] = v
        v = []
    for name, outline in [
        ("wing", [(-0.5, -0.5), (0.5, -0.5), (0.14, 0.5), (-0.15, 0.5)]),
        ("fin", [(-0.5, -0.5), (0.5, -0.5), (0.36, 0.5), (0.04, 0.5)]),
        ("paper", [(-0.5, 0), (0.5, -0.5), (0.30, 0), (0.5, 0.5)]),
    ]:
        for i, (x, y) in enumerate(outline):
            a, b = outline[(i + 1) % len(outline)]
            poly([(x, y, -0.5), (a, b, -0.5), (a, b, 0.5), (x, y, 0.5)])
        poly([(x, y, 0.5) for x, y in outline])
        poly([(x, y, -0.5) for x, y in reversed(outline)])
        out[name] = v
        v = []
    return out


VS = """#version 330
uniform mat4 vp;in vec3 pos,nrm;in vec4 c0,c1,c2,c3;in vec3 tint;out vec3 shade;
void main(){mat4 m=mat4(c0,c1,c2,c3);vec3 n=normalize(mat3(m)* (nrm / vec3(dot(c0.xyz,c0.xyz),dot(c1.xyz,c1.xyz),dot(c2.xyz,c2.xyz))));float sun=max(dot(n,normalize(vec3(-.48,-.70,1.2))),0);float edge=max(n.z,0);shade=tint*(.67+.29*sun+.07*edge);gl_Position=vp*m*vec4(pos,1);}
"""  # noqa: E501
FS = """#version 330
in vec3 shade;out vec4 frag;void main(){frag=vec4(shade,1.0);}"""
HVS = """#version 330
uniform mat4 vp,model;uniform float gait,gesture,keep;uniform vec3 tint;
in vec3 p0,n0,p1,n1,p2,n2,p3,n3,col;out vec3 shade;
void main(){float a=max(gait,0),b=max(-gait,0);vec3 pos=p0+(p1-p0)*a+(p2-p0)*b+(p3-p0)*gesture;vec3 n=normalize(mat3(model)*(n0+(n1-n0)*a+(n2-n0)*b+(n3-n0)*gesture));vec3 tt=mix(tint,vec3(1),keep*step(col.g+.04,col.r)*step(col.b+.02,col.g)*step(.45,col.r));shade=col*tt*(.71+.32*max(dot(n,normalize(vec3(-.5,-.8,1.1))),0));gl_Position=vp*model*vec4(pos,1);}"""  # noqa: E501
TVS = """#version 330
uniform mat4 mvp; in vec3 pos; in vec2 tex;out vec2 uv;void main(){uv=tex;gl_Position=mvp*vec4(pos,1);}"""
TFS = """#version 330
uniform sampler2D surface;in vec2 uv;out vec4 frag;void main(){frag=texture(surface,uv);if(frag.a<.25)discard;}"""  # noqa: E501

MVS = """#version 330
uniform mat4 vp,model;in vec3 pos,nrm;in vec2 tex;out vec2 uv;out float lum;
void main(){vec3 n=normalize(mat3(model)*nrm);float sun=max(dot(n,normalize(vec3(-.48,-.70,1.2))),0);lum=.62+.36*sun+.06*max(n.z,0);uv=tex;gl_Position=vp*model*vec4(pos,1);}"""  # noqa: E501
MFS = """#version 330
uniform sampler2D surface;uniform vec4 flat_c;uniform vec3 tint;uniform int textured;in vec2 uv;in float lum;out vec4 frag;
void main(){vec4 c=textured==1?texture(surface,uv):flat_c;if(c.a<.3)discard;frag=vec4(c.rgb*tint*lum,1.0);}"""  # noqa: E501


class Studio:
    def __init__(self, w=900, h=820, fit_height=True, zoom=1.0):
        # fit_height: mantém a altura do palco 1080x738 (16:9). Em 9:16 (fit_height=False) mantém a largura.
        # zoom: multiplica o raio da câmera (menor = mais perto).
        self.fit_height = fit_height
        self.zoom = zoom
        # safe: (x0,y0,x1,y1) em pixels; se definido, os letreiros 3D são encaixados nele (letreiros.py). None = não mexe.  # noqa: E501
        self.safe = None
        self.fit_log = []
        self.shift = (0, 0)
        self.bg = "F4F1E8"
        self.w, self.h = w, h
        self.ctx = ctx = gl.create_standalone_context(backend="egl")
        self.fbo = ctx.simple_framebuffer((w, h), components=3)
        self.fbo.use()
        ctx.enable(gl.DEPTH_TEST)
        self.p = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.hp = ctx.program(vertex_shader=HVS, fragment_shader=FS)
        self.tp = ctx.program(vertex_shader=TVS, fragment_shader=TFS)
        self.mp = ctx.program(vertex_shader=MVS, fragment_shader=MFS)
        self.malhas = {}
        self.texturas = {}
        quad = np.array(
            [
                [-0.5, 0, 0, 0, 1],
                [0.5, 0, 0, 1, 1],
                [0.5, 0, 1, 1, 0],
                [-0.5, 0, 0, 0, 1],
                [0.5, 0, 1, 1, 0],
                [-0.5, 0, 1, 0, 0],
            ],
            "f4",
        )
        self.quad = ctx.vertex_array(self.tp, [(ctx.buffer(quad), "3f 2f", "pos", "tex")])
        self.geo = {}
        for k, d in shapes().items():
            ib = ctx.buffer(reserve=19 * 4 * 3000)
            va = ctx.vertex_array(
                self.p,
                [
                    (ctx.buffer(np.array(d, "f4")), "3f 3f", "pos", "nrm"),
                    (ib, "4f 4f 4f 4f 3f /i", "c0", "c1", "c2", "c3", "tint"),
                ],
            )
            self.geo[k] = (va, ib)
        self.people = {}
        for path in (HERE / "arte").glob("*.npz"):
            a = np.load(path)
            buf = np.hstack([a[k] for k in ("idle", "left", "right", "reach", "colors")]).astype("f4")
            self.people[path.stem] = ctx.vertex_array(
                self.hp,
                [(ctx.buffer(buf), "3f " * 8 + "3f", "p0", "n0", "p1", "n1", "p2", "n2", "p3", "n3", "col")],
                index_buffer=ctx.buffer(a["faces"].astype("i4")),
            )
        self.reset()

    def reset(self):
        self.draw = defaultdict(list)
        self.meshes = []
        self.actors = []
        self.rosto = None
        self.cam_base = None
        self.texts = []
        self.parent = np.eye(4, dtype="f4")
        # (posição do ator, expressão): o ator nessa posição usa a variante <papel>_<expressão>.
        self.face_map = []

    def camera(self, target, radius, yaw=0.46, pitch=0.48):
        # Mantém a altura visível do palco original (1080x738) em qualquer proporção; 1.0 para o original.
        if self.fit_height:
            radius = radius * (738 / 1080) / (self.h / self.w)
        radius = radius * self.zoom
        self.radius = radius
        self.cam_base = (target, radius / self.zoom, yaw, pitch)
        F = np.array([math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)])
        R = unit(np.cross([0, 0, 1], F))
        U = np.cross(F, R)
        self.cam_right = R.astype("f4")
        self.cam_up = U.astype("f4")
        M = np.eye(4)
        M[:3, :3] = [R, U, F]
        M[:3, 3] = -M[:3, :3] @ np.array(target)
        proj = np.diag([2 / radius, 2 / radius * self.w / self.h, -1 / 40, 1])
        # shift: desloca o enquadramento em pixels (x para a direita, y para baixo), para manter a ação na zona segura do Reels.  # noqa: E501
        T = np.eye(4)
        T[0, 3] = self.shift[0] * 2 / self.w
        T[1, 3] = -self.shift[1] * 2 / self.h
        self.vp = (T @ proj @ M).astype("f4")

    def obj(self, k, p, s, c, rot=(0, 0, 0)):
        m = self.parent @ trans(p, s, rot)
        self.draw[k].append((*m.T.ravel(), *color(c)))

    def mesh(self, name, p=(0, 0, 0), k=1.0, rot=(0, 0, 0), tint=(1, 1, 1), cull=None):
        # k: escala (número ou trio); cull: raio (m) para pular a peça quando fora do quadro.
        # Malha glTF (Y para cima, frente em +Z) -> mundo (x, -z, y): frente da fachada fica no lado -y, de frente para a câmera.  # noqa: E501
        sc = tuple(k) if hasattr(k, "__len__") else (k,) * 3
        self.meshes.append((name, self.parent @ trans(p, sc, rot) @ GLTF_PARA_MUNDO, tint, cull))

    def _malha(self, name):
        if name not in self.malhas:
            from malhas import carregar

            self.malhas[name] = carregar(self, name)
        return self.malhas[name]

    def ang_rosto(self, angle):
        # Close no rosto: o ator escolhido (self.rosto = (índice, quanto, ângulo para a câmera, expressão)) gira para a câmera.  # noqa: E501
        r = getattr(self, "rosto", None)
        if not r or len(self.actors) != r[0]:
            return angle
        d = (r[2] - angle + math.pi) % math.tau - math.pi
        return angle + d * r[1]

    def actor(self, role, p, scale=1, angle=0, gait=0, reach=0, tint=(1, 1, 1)):
        r = getattr(self, "rosto", None)
        if r and len(self.actors) == r[0]:
            angle = self.ang_rosto(angle)
        if r and len(self.actors) == r[0] and r[1] > 0.35:
            tint = (1, 1, 1)
        ex = (r[3] if r and len(self.actors) == r[0] and r[1] > 0.35 and r[3] else None) or getattr(
            self, "expr_shot", None
        )
        if ex and f"{role}_{ex}" in self.people:
            role = f"{role}_{ex}"
        for fp, expr in getattr(self, "face_map", []):
            if abs(p[0] - fp[0]) < 0.05 and abs(p[1] - fp[1]) < 0.05:
                role = f"{role}_{expr}"
                break
        self.actors.append((role, self.parent @ trans(p, (scale,) * 3, (0, 0, angle)), gait, reach, tint))

    def sign(self, s, p, w, h, bg="142D3A", ink="FFF3D9", angle=0):
        self.texts.append((s, self.parent @ trans(p, (w, 1, h), (0, 0, angle)), bg, ink))

    @lru_cache(maxsize=100)  # noqa: B019
    def decal(self, s, bg, ink):
        im = Image.new("RGB", (768, 160), "#" + bg)
        d = ImageDraw.Draw(im)
        fs = 110
        while True:
            f = ImageFont.truetype(str(FONT), fs)
            if d.textlength(s, font=f) < 725:
                break
            fs -= 3
        d.text((384, 76), s, font=f, fill="#" + ink, anchor="mm")
        return self.ctx.texture(im.size, 3, im.tobytes())

    def fit_signs(self):
        from letreiros import fit

        self.fit_log = fit(self, self.safe) if self.safe else []
        return self.fit_log

    def render(self):
        self.fit_signs()
        self.fbo.clear(*color(self.bg), 1, depth=1)
        for pr in [self.p, self.hp]:
            pr["vp"].write(self.vp.T.tobytes())
        for k, rows in self.draw.items():
            va, ib = self.geo[k]
            ib.write(np.array(rows, "f4"))
            va.render(instances=len(rows))
        self.mp["vp"].write(self.vp.T.tobytes())
        for name, m, tint, cull in self.meshes:
            if cull is not None:
                c = self.vp @ np.append(m[:3, 3], 1)
                if (
                    abs(c[0]) > 1 + cull * 2 / self.radius
                    or abs(c[1]) > 1 + cull * 2 / self.radius * self.w / self.h
                ):
                    continue
            self.mp["model"].write(m.T.tobytes())
            self.mp["tint"].value = tuple(tint)
            for va, tex, cor in self._malha(name):
                self.mp["textured"].value = int(tex is not None)
                self.mp["flat_c"].value = tuple(cor)
                if tex is not None:
                    tex.use(0)
                    self.mp["surface"].value = 0
                va.render()
        for role, m, g, r, tint in self.actors:
            self.hp["model"].write(m.T.tobytes())
            self.hp["gait"].value = g
            self.hp["gesture"].value = r
            self.hp["tint"].value = tuple(tint[:3])
            self.hp["keep"].value = (
                float(tint[3]) if len(tint) > 3 else 0.0
            )  # 4º valor = 1: o tom não pinta a pele
            self.people[role].render()
        for t, m, b, i in self.texts:
            self.tp["mvp"].write((self.vp @ m).T.tobytes())
            self.decal(t, b, i).use()
            self.quad.render()
        return Image.frombytes("RGB", (self.w, self.h), self.fbo.read(components=3, alignment=1)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )

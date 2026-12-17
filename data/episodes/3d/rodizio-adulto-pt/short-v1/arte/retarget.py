"""Leva clipes da Quaternius UAL (esqueleto Unreal) para o esqueleto de nomes Mixamo do MPFB.

Base: ../../../piloto-riggado/short-v1/converter_blender.py (a explicação do método está lá): alinha a
direção dos membros nas poses de repouso e copia a rotação de cada osso no mundo, quadro a quadro.
"""

from __future__ import annotations

from pathlib import Path

import bpy
from mathutils import Matrix

MAPA = {
    "pelvis": "Hips",
    "spine_01": "Spine",
    "spine_02": "Spine1",
    "spine_03": "Spine2",
    "neck_01": "Neck",
    "Head": "Head",
}
DIRECAO: dict[str, str] = {}  # osso do alvo -> filho que dá a direção usada no alinhamento pose A x pose T
DEDOS = (("index", "Index"), ("middle", "Middle"), ("ring", "Ring"), ("pinky", "Pinky"), ("thumb", "Thumb"))
for s, lado in (("l", "Left"), ("r", "Right")):
    MAPA.update(
        {
            f"clavicle_{s}": f"{lado}Shoulder",
            f"upperarm_{s}": f"{lado}Arm",
            f"lowerarm_{s}": f"{lado}ForeArm",
            f"hand_{s}": f"{lado}Hand",
            f"thigh_{s}": f"{lado}UpLeg",
            f"calf_{s}": f"{lado}Leg",
            f"foot_{s}": f"{lado}Foot",
            f"ball_{s}": f"{lado}ToeBase",
        }
    )
    DIRECAO.update(
        {
            f"{lado}Shoulder": f"{lado}Arm",
            f"{lado}Arm": f"{lado}ForeArm",
            f"{lado}ForeArm": f"{lado}Hand",
            f"{lado}Hand": f"{lado}HandMiddle1",
            f"{lado}UpLeg": f"{lado}Leg",
            f"{lado}Leg": f"{lado}Foot",
            f"{lado}Foot": f"{lado}ToeBase",
        }
    )
    for dedo, nome in DEDOS:
        for i in (1, 2, 3):
            MAPA[f"{dedo}_0{i}_{s}"] = f"{lado}Hand{nome}{i}"
        DIRECAO[f"{lado}Hand{nome}1"] = f"{lado}Hand{nome}2"
        DIRECAO[f"{lado}Hand{nome}2"] = f"{lado}Hand{nome}3"
INV = {v: k for k, v in MAPA.items()}


def importar(caminho: Path):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(caminho))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    if arm.animation_data:
        for trilha in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(trilha)
    return arm, novos


def usar_acao(arm, acao) -> None:
    arm.animation_data_create()
    arm.animation_data.action = acao
    if getattr(arm.animation_data, "action_slot", None) is None and getattr(acao, "slots", None):
        arm.animation_data.action_slot = acao.slots[0]


def acao_de(nome: str, arm):
    """A ação importada com esse nome que pertence a este armature (o importador pode sufixar .001)."""
    candidatas = [a for a in bpy.data.actions if a.name == nome or a.name.startswith(nome + ".")]
    for a in candidatas:
        usar_acao(arm, a)
        if any(fc.data_path.startswith("pose.bones") for fc in _curvas(a)):
            return a
    raise SystemExit(f"ação não encontrada: {nome}")


def _curvas(acao):
    if hasattr(acao, "layers") and acao.layers:
        for camada in acao.layers:
            for faixa in camada.strips:
                for bag in faixa.channelbags:
                    yield from bag.fcurves
    else:
        yield from acao.fcurves


def comprimento_perna(arm, coxa: str, pe: str) -> float:
    b = arm.data.bones
    return (b[coxa].head_local - b[pe].head_local).length


def medir_passada(nome: str, ual: Path) -> dict:
    """Metros por ciclo de um andar, na versão com root motion (deslocamento do pelvis no ciclo)."""
    arm, novos = importar(ual / "UAL1_Standard_RM.glb")
    acao = acao_de(nome, arm)
    ini, fim = (int(round(x)) for x in acao.frame_range)
    pos = []
    for f in (ini, fim):
        bpy.context.scene.frame_set(f)
        pos.append((arm.matrix_world @ arm.pose.bones["pelvis"].matrix).translation.copy())
    apagar(novos)
    return {"metros_fonte": round((pos[1] - pos[0]).length, 4), "duracao_s": round((fim - ini) / 30, 4)}


def apagar(objs: list) -> None:
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        if a.get("novo") is None:  # os clipes já levados ficam
            bpy.data.actions.remove(a)


def referencia(alvo, fonte) -> tuple[dict, dict]:
    """Pose de referência do alvo (espaço do armature), com braços, pernas e dedos alinhados ao UAL."""
    R = {b.name: b.matrix_local.copy() for b in alvo.data.bones}
    S = {b.name: b.matrix_local.copy() for b in fonte.data.bones}
    ref: dict[str, Matrix] = {}

    def visitar(b):
        pai = b.parent
        M = R[b.name].copy() if pai is None else ref[pai.name] @ R[pai.name].inverted() @ R[b.name]
        filho = DIRECAO.get(b.name)
        if filho and filho in R and b.name in INV and filho in INV:
            cabeca = M.translation.copy()
            cabeca_filho = M @ (R[b.name].inverted() @ R[filho].translation)
            d_alvo = (cabeca_filho - cabeca).normalized()
            d_fonte = (S[INV[filho]].translation - S[INV[b.name]].translation).normalized()
            giro = d_alvo.rotation_difference(d_fonte).to_matrix().to_4x4()
            M = Matrix.Translation(cabeca) @ giro @ M.to_3x3().to_4x4()
        ref[b.name] = M
        for c in b.children:
            visitar(c)

    for b in alvo.data.bones:
        if b.parent is None:
            visitar(b)
    return R, ref


def posar_quadro(alvo, raiz, quadro: dict, ctx: dict) -> None:
    """Calcula e grava a pose de um quadro no alvo, osso por osso, do quadril para as pontas."""
    R, ref, S_rest, k_perna, anterior = ctx["R"], ctx["ref"], ctx["S_rest"], ctx["k_perna"], ctx["anterior"]
    S, f = quadro["S"], quadro["f"]
    pose: dict[str, Matrix] = {}
    pilha = [raiz]
    while pilha:
        b = pilha.pop()
        pai = b.parent
        base = R[b.name].copy() if pai is None else pose[pai.name] @ R[pai.name].inverted() @ R[b.name]
        src = INV.get(b.name)
        if src:
            W = S[src].to_quaternion() @ S_rest[src].to_quaternion().inverted() @ ref[b.name].to_quaternion()
            if pai is None:
                P = ref[b.name].translation + (S[src].translation - S_rest[src].translation) * k_perna
            else:
                P = base.translation
            B = base.inverted() @ (Matrix.Translation(P) @ W.to_matrix().to_4x4())
        else:
            B = Matrix.Identity(4)
        pose[b.name] = base @ B
        pb = alvo.pose.bones[b.name]
        q = B.to_quaternion()
        if b.name in anterior:
            q.make_compatible(anterior[b.name])
        anterior[b.name] = q
        pb.rotation_quaternion = q
        pb.location = B.translation if pai is None else (0.0, 0.0, 0.0)
        pb.keyframe_insert("rotation_quaternion", frame=f)
        if pai is None:
            pb.keyframe_insert("location", frame=f)
        pilha.extend(b.children)


def retarget(alvo, fonte, acao_fonte, nome: str, k_perna: float, R: dict, ref: dict):
    ini, fim = (int(round(x)) for x in acao_fonte.frame_range)
    nova = bpy.data.actions.new(nome)
    nova.use_fake_user = True
    nova["novo"] = 1
    usar_acao(fonte, acao_fonte)
    usar_acao(alvo, nova)
    for pb in alvo.pose.bones:
        pb.rotation_mode = "QUATERNION"
    ctx = {
        "R": R,
        "ref": ref,
        "k_perna": k_perna,
        "anterior": {},
        "S_rest": {b.name: b.matrix_local.copy() for b in fonte.data.bones},
    }
    raiz = next(b for b in alvo.data.bones if b.parent is None)
    for f in range(ini, fim + 1):
        bpy.context.scene.frame_set(f)
        posar_quadro(alvo, raiz, {"f": f, "S": {pb.name: pb.matrix.copy() for pb in fonte.pose.bones}}, ctx)
    return nova, (fim - ini) / 30


def clipes(alvo, nomes: list[str], cache: Path) -> tuple[dict, dict]:
    ual = cache / "quaternius-ual" / "x" / "Universal Animation Library[Standard]" / "Unreal-Godot"
    medidas = {
        n: medir_passada(n, ual) for n in nomes if n.startswith("Walk")
    }  # antes de existirem clipes homônimos
    fonte, novos = importar(ual / "UAL1_Standard.glb")
    k = comprimento_perna(alvo, "LeftUpLeg", "LeftFoot") / comprimento_perna(fonte, "thigh_l", "foot_l")
    R, ref = referencia(alvo, fonte)
    fontes = {n: acao_de(n, fonte) for n in nomes}
    feitos = {n: round(retarget(alvo, fonte, a, f"clipe_{n}", k, R, ref)[1], 4) for n, a in fontes.items()}
    apagar(novos)
    for a in bpy.data.actions:
        a.name = a.name.replace("clipe_", "")
    passada = {n: {**p, "metros_por_ciclo": round(p["metros_fonte"] * k, 4)} for n, p in medidas.items()}
    alvo.animation_data.action = None
    for pb in alvo.pose.bones:
        pb.custom_shape = None
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    return feitos, {"k_perna": round(k, 4), **passada}

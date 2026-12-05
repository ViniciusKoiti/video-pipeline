# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Enquadramento 9:16 de cada capítulo e ajustes dos textos que tinham posição fixa em 16:9."""

# VC(t) devolve {x: alvo horizontal no mundo, k: fração da largura 16:9, dy, d: recuo da câmera}
VC = {
    1: """function VC(t) {
  if (t >= SF) return { k: 0.6 };
  if (t < S1) return entre(t, ...insere) ? { k: 0.75, dy: 0.0 } : { k: 0.6 };
  if (t < S3) return { k: 0.72 };
  if (t < S4) return { k: 0.76 };
  if (t < S5) return { k: 0.72 };
  if (t < S6) return { k: 0.64 };
  if (t < S8) return { k: 0.92, d: 1.12, dy: -0.1 };
  if (t < S9) return { k: 0.86, d: 1.05 };
  if (t < S10) return { k: 0.76 };
  if (t < S11) return { k: 0.72 };
  return { k: 0.9, d: 1.12 };
}""",
    2: """function VC(t) {
  if (t >= SF) return { k: 0.66 };
  if (t < S1) return { k: 0.6 };
  if (t < S2) return { k: 0.86, d: 1.05 };
  if (t < S3) return { k: 0.66 };
  if (t < S4) return { k: 0.64 };
  if (t < S5) return { k: 0.97, d: 1.04 };
  if (t < S6) return { k: 0.7 };
  if (t < S7) return { k: 0.66 };
  return { k: 0.8 };
}""",
    3: """function VC(t) {
  if (t >= SF) return { x: -0.45, k: 0.76 };
  if (t < A1) return { x: -0.4, k: 0.84 };
  if (t < A2) { const v = [-2.8, -2.1, -1.2, 1.9, 2.8]; let x = v[0]; for (let j = 1; j < 5; j++) x = lerp(x, v[j], corte(t, saiEm(j) - 0.35, saiEm(j) + 0.25)); return { x, k: 0.66 }; }
  if (t < A3) return { x: 0.9, k: 0.7 };
  if (t < A4) return { x: 0.6, k: 0.74 };
  if (t < A5) return { x: lerp(1.5, 0.4, corte(t, M.pede - 0.3, M.nao)), k: 0.74 };
  if (t < A6) return { x: 0.55, k: 0.78 };
  if (t < A7) return { x: -0.4, k: 0.86, d: 1.06 };
  return { x: -0.12, k: 0.82 };
}""",
    4: """function VC(t) {
  if (t >= SF) { const a = corte(t, M.guardiao - 0.6, M.guardiao + 0.3); return { x: lerp(-0.15, -1.25, a), k: lerp(0.64, 0.72, a) }; }
  if (t < A1) return { x: -0.9, k: 0.62 };
  if (t < A2) return { x: lerp(-2.0, 0.0, corte(t, A1, M.encontra + 0.5)), k: 0.6 };
  if (t < A3) return { x: -0.45, k: 0.52 };
  if (t < A4) return { x: 0.0, k: 0.56 };
  if (t < A5) return { x: -0.1, k: 0.84 };
  if (t < A6) { const v = [-3.7, -2.0, -0.2, 1.4, 2.2], m = ["vinte", "quarenta", "oitenta", "cento"]; let x = v[0]; m.forEach((n, j) => { x = lerp(x, v[j + 1], corte(t, M[n] - 0.4, M[n] + 0.4)); }); return { x, k: 0.62 }; }
  return { x: 0.05, k: 0.76 };
}""",
    5: """function VC(t) {
  if (t >= SF) { const a = corte(t, M.correu - 0.5, M.correu + 0.9); return { x: lerp(-1.4, 1.5, a), k: lerp(0.68, 0.76, a) }; }
  if (t < A1) return { x: -0.15, k: 0.68 };
  if (t < A3) return { x: lerp(-1.6, 1.0, corte(t, M.guardiao - 0.5, M.guardiao + 0.5)), k: 0.72 };
  if (t < A4) return { x: lerp(-1.7, 2.3, corte(t, M.render - 0.6, M.render + 0.2)), k: 0.64 };
  if (t < A5) return { x: lerp(-1.4, 1.2, corte(t, M.ninguem - 0.6, M.ninguem + 0.3)), k: 0.7 };
  if (t < A6) return { x: 0.3, k: 0.74 };
  return { x: 0.0, k: 0.64 };
}""",
    6: """function VC(t) {
  if (t >= SF) return { x: -0.8, k: 0.68 };
  if (t < A1) { const a = corte(t, M.todo - 0.4, M.todo + 0.4); return { x: lerp(-0.95, 0.7, a), k: lerp(0.6, 0.74, a) }; }
  if (t < A2) return { x: lerp(-1.5, 2.0, corte(t, M.noticia - 0.4, M.noticia + 0.6)), k: 0.66 };
  if (t < A3) { const p = corte(t, M.pilha - 0.3, M.pilha + 0.4) * (1 - corte(t, M.fila - 0.35, M.fila + 0.35)); return { x: lerp(-1.0, -2.4, p), k: lerp(0.74, 0.66, p) }; }
  if (t < A4) return { x: 0.0, k: 0.76 };
  const a = corte(t, M.pescador - 0.2, SF); return { x: lerp(0.0, 2.6, a), k: lerp(0.8, 0.62, a) };
}""",
}

PULAR = {1: ["n6"]}

# (texto na cena.js 16:9, texto na vertical); cada um precisa aparecer exatamente uma vez
TEXTOS = {
    1: [
        ("ctx.translate(950, 170); ctx.rotate(-0.07)", "ctx.translate(SX, 390); ctx.rotate(-0.07)"),
        ("ctx.translate(L / 2, 505); ctx.rotate(-0.035)", "ctx.translate(SX, 390); ctx.rotate(-0.035)"),
        ('ctx.font = "900 92px sans-serif"', 'ctx.font = "900 78px sans-serif"'),
        ("ctx.translate(0, -sai * 160);", "ctx.translate(SX - L / 2, 190 - sai * 160);"),
        ('textoGrande("100", L / 2 + 20, 215,', 'textoGrandeLargo("100", L / 2 + 20, 215,'),
        ('textoGrande("CONCHAS", L / 2 + 20, 280,', 'textoGrandeLargo("CONCHAS", L / 2 + 20, 280,'),
    ],
    2: [
        ('textoGrande("×2 ?", 960, 220,', 'textoGrande("×2 ?", SX, 380,'),
        ("L / 2, 600 - 36, 86,", "SX, 720, 86,"),
        ("Math.min(560, y), 70,", "Math.min(740, y), 70,"),
    ],
    3: [
        ('textoGrande("?", 1030, 300,', 'textoGrande("?", 540, 430,'),
        ('textoGrande("TRANCADO", L / 2, 175,', 'textoGrande("TRANCADO", SX, 390,'),
        ('textoGrande("+160", 1095, 195,', 'textoGrande("+160", SX, 390,'),
        ('textoGrande("PAGOU SÓ NO PAPEL", L / 2, 175,', 'textoGrande("PAGOU SÓ NO PAPEL", SX, 390,'),
        ('textoGrande("200 DE VERDADE", x, 190, 50,', 'textoGrande("200 DE VERDADE", 200, 345, 34,'),
        ('etiqueta([x, 236], "conchas no cofre"', 'etiqueta([200, 392], "conchas no cofre"'),
        ('textoGrande("360 ANOTADAS", x, 180, 62,', 'textoGrande("360 ANOTADAS", 480, 455, 38,'),
        (
            'etiqueta([L / 2, 575], "+160 só existem no papel"',
            'etiqueta([SX, 715], "+160 só existem no papel"',
        ),
        (
            'etiqueta([L / 2, 575], "enquanto ninguém sacar tudo junto"',
            'etiqueta([SX, 715], "enquanto ninguém sacar tudo junto"',
        ),
    ],
    4: [
        ('textoGrande("160?", 1010, 320,', 'textoGrande("160?", SX, 410,'),
        ('textoGrande("300?", 1000, 300,', 'textoGrande("300?", 480, 410,'),
        ('textoGrande("NÃO MATA FOME", L / 2, 165,', 'textoGrande("NÃO MATA FOME", SX, 385,'),
        ('textoGrande("NÃO CONSTRÓI CASA", L / 2, 165,', 'textoGrande("NÃO CONSTRÓI CASA", SX, 385,'),
        ('textoGrande("MAS CHAMA ATENÇÃO", L / 2, 150,', 'textoGrande("MAS CHAMA ATENÇÃO", SX, 380,'),
        ('textoGrande("A BOLHA", 1045, 245,', 'textoGrande("A BOLHA", 480, 385,'),
        ("xis([x + 200, y], k1(t, M.fome - 0.15", "xis([x + 110, y], k1(t, M.fome - 0.15"),
        ("xis([x + 200, y - 60]", "xis([x + 110, y - 60]"),
    ],
    5: [
        ('textoGrande("MURCHAR?", 255, 280,', 'textoGrande("MURCHAR?", SX, 395,'),
        (
            "if (t >= M.caro) { const [x, y] = acima(ELENCO.K, 0.5);",
            "if (t >= M.caro && t < M.render - 0.5) { const [x, y] = acima(ELENCO.K, 0.5);",
        ),
        ('etiqueta([L / 2, 165], "a dívida ficou"', 'etiqueta([SX, 385], "a dívida ficou"'),
        ('textoGrande("INTEIRA", 1095, 195,', 'textoGrande("INTEIRA", SX, 385,'),
        ('balao([205, 330], "peixe"', 'balao([130, 560], "peixe"'),
        ('balao([205, 520], "sandalia"', 'balao([130, 720], "sandalia"'),
        ('etiqueta([205, 160], "VALOR REAL"', 'etiqueta([175, 345], "VALOR REAL"'),
        ('etiqueta([1075, 160], "SÓ EUFORIA"', 'etiqueta([495, 345], "SÓ EUFORIA"'),
        (
            "ctx.translate(1075, 335); const e = mola(ke); ctx.scale(e * 3.6, e * 3.6)",
            "ctx.translate(535, 520); const e = mola(ke); ctx.scale(e * 2.5, e * 2.5)",
        ),
        ("xis([1075, 335]", "xis([535, 520]"),
    ],
    6: [
        ("if (t >= M.consegue && t < M.cada) {", "if (t >= M.consegue && t < M.noticia - 0.3) {"),
        (
            'etiqueta([L / 2, 575], "360 − 200 = 160: a dívida da pedra"',
            'etiqueta([SX, 715], "360 − 200 = 160: a dívida da pedra"',
        ),
        (
            'textoGrande(t >= M.faltam ? "FALTAM 160" : "PROMETIA 360", x, 180, 56,',
            'textoGrande(t >= M.faltam ? "FALTAM 160" : "PROMETIA 360", 470, 455, 40,',
        ),
        ('textoGrande("HAVIA 200", x, 190, 56,', 'textoGrande("HAVIA 200", 200, 345, 40,'),
        ('etiqueta([x, 238], "agora: zero"', 'etiqueta([200, 394], "agora: zero"'),
    ],
}

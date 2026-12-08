"""Marcadores de seção e de voz da letra de um clipe (`clipe_tempos.py`). Sem rede nem áudio."""

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "ferramentas" / "clipe_tempos.py"

LETRA = """\
[Intro - Slow Melancholic Sanfona, Folk Lament, Warm Emotional Male Vocal]
Quando eu olhei a minha vinha

[Beat Drop - Dark Atmospheric Trap Beat with Accordion Riff]

[Verse 1 - Agile Brazilian Rap, Male Vocal 1: Nabote]
Terra dura, sol rachando

[Pre-Chorus - Rising Tension, Heavy Guitar Swell, Raspy Male Vocal 1]
Vem com ouro, vem com troca

[Interlude - Dark Minimalist Bass, Sinister Spoken-Sung Dialogue]
[Deep Dark Male Vocal 2: The State]
Entrega a chave da tua terra
[Male Vocal 1: Nabote]
Eu não pedi tua tutela!

[Chorus - Epic Anthemic Forró-Rock]
Enquanto a raiz tocar o chão

[Guitar & Sanfona Solo - Dramatic Dark Transition]

[Chorus - Final Explosion, Full Choir]
Enquanto a raiz tocar o chão

[Outro - Slow Regional Xote]
Falso rei aqui não tem vez não!
[Fade out with lone melancholic sanfona note]
"""


def _carregar() -> ModuleType:
    spec = importlib.util.spec_from_file_location("clipe_tempos", SCRIPT)
    assert spec is not None and spec.loader is not None
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_secoes_sem_letra_nao_geram_versos_e_a_vez_conta_so_as_com_marcador() -> None:
    linhas = _carregar().parse_lyrics(LETRA)
    assert [(i["secao"], i["vez"]) for i in linhas] == [
        ("intro", 1), ("verso", 1), ("pre", 1), ("fala", 1), ("fala", 1),
        ("refrao", 1), ("refrao", 2), ("outro", 1),
    ]


def test_voz_vem_do_estilo_da_secao_ou_da_tag_sozinha_e_zera_na_proxima_secao() -> None:
    linhas = _carregar().parse_lyrics(LETRA)
    assert [i.get("voz") for i in linhas] == [None, "Nabote", None, "The State", "Nabote", None, None, None]


def test_letra_sem_voz_nao_ganha_o_campo() -> None:
    linhas = _carregar().parse_lyrics("[Chorus: Explosive]\nA planilha é tua")
    assert linhas == [{"secao": "refrao", "vez": 1, "texto": "A planilha é tua"}]


def test_marcador_desconhecido_para_com_mensagem_clara() -> None:
    with pytest.raises(SystemExit, match="marcador desconhecido"):
        _carregar().parse_lyrics("[Chrous]\nvinha")

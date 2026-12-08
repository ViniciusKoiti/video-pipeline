"""Corte de trechos de um clipe de letra (`clipe_cortar.py`). Sem rede nem áudio."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "ferramentas" / "clipe_cortar.py"
spec = importlib.util.spec_from_file_location("clipe_cortar", SCRIPT)
assert spec and spec.loader
clipe_cortar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clipe_cortar)


def _linha(texto: str, ini: float, fim: float) -> dict:
    return {"secao": "intro", "vez": 1, "texto": texto, "ini": ini, "fim": fim,
            "palavras": [{"t": texto, "ini": ini, "ok": True}]}


LETRA = {"duracao": 50.0,
         "linhas": [_linha("a", 1, 5), _linha("b", 12, 15), _linha("c", 21, 24), _linha("d", 32, 36)]}


def test_desloca_o_que_vem_depois_e_remove_o_que_cai_dentro() -> None:
    corte = {"cortes": [{"a": 6.0, "b": 11.0, "fade": 0.5}, {"a": 16.0, "b": 30.0, "fade": 0.2}]}
    saida = clipe_cortar.cortar_letra(LETRA, corte)
    visto = [(x["texto"], x["ini"], x["fim"]) for x in saida["linhas"]]
    assert visto == [("a", 1, 5), ("b", 7, 10), ("d", 13, 17)]
    assert saida["linhas"][2]["palavras"][0]["ini"] == 13
    assert saida["duracao"] == 31.0


def test_verso_que_cruza_a_borda_do_corte_e_erro() -> None:
    with pytest.raises(SystemExit, match="cruza"):
        clipe_cortar.cortar_letra(LETRA, {"cortes": [{"a": 13.0, "b": 20.0, "fade": 0.2}]})


def test_correcao_de_palavra_vale_antes_do_corte() -> None:
    letra = {"duracao": 20.0, "linhas": [_linha("a", 0, 8)]}
    corte = {"cortes": [{"a": 2.0, "b": 6.0, "fade": 0.5}],
             "palavras": [{"linha": 0, "palavra": 0, "ini": 7.0}]}
    assert clipe_cortar.cortar_letra(letra, corte)["linhas"][0]["ini"] == 3.0


def test_filtro_liga_os_trechos_com_crossfade() -> None:
    f = clipe_cortar.filtro_audio([{"a": 2.0, "b": 12.0, "fade": 0.5}, {"a": 20.8, "b": 30.9, "fade": 0.2}])
    assert "atrim=0.0:2.0" in f and "atrim=11.5:20.8" in f and "atrim=30.7[" not in f and "atrim=30.7," in f
    assert "acrossfade=d=0.5" in f and "acrossfade=d=0.2" in f

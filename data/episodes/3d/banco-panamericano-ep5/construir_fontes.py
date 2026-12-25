"""Extrai parágrafos das páginas baixadas (em /tmp/ep5fontes) e grava fontes/source-NN.md com IDs.
Uso: python construir_fontes.py <pasta_origem> <pasta_saida>   (a lista de fontes está abaixo)."""

import hashlib
import html
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)


class P(HTMLParser):
    def __init__(s):
        super().__init__()
        s.paras = []
        s.buf = None
        s.skip = 0

    def handle_starttag(s, t, a):
        if t in ("script", "style", "noscript"):
            s.skip += 1
        if t in ("p", "h1", "h2", "h3", "li", "blockquote") and not s.skip:
            s.buf = []

    def handle_endtag(s, t):
        if t in ("script", "style", "noscript"):
            s.skip = max(0, s.skip - 1)
        if t in ("p", "h1", "h2", "h3", "li", "blockquote") and s.buf is not None:
            x = re.sub(r"\s+", " ", html.unescape("".join(s.buf))).strip()
            if len(x) > 25:
                s.paras.append(x)
            s.buf = None

    def handle_data(s, d):
        if s.buf is not None and not s.skip:
            s.buf.append(d)


def paras_html(p):
    q = P()
    q.feed(p.read_text(encoding="utf-8", errors="replace"))
    seen, out = set(), []
    for x in q.paras:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def paras_pdf(p):
    t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
    out = []
    for blk in re.split(r"\n\s*\n", t):
        s = re.sub(r"\s+", " ", " ".join(l.strip() for l in blk.split("\n") if l.strip()))  # noqa: E741
        if len(s) > 30:
            out.append(s)
    return out


# (id, arquivo, título, url, tipo)
FONTES = [
    (
        "source-01",
        "band.html",
        'Band, "Silvio Santos quase faliu após fraude bilionária no Banco PanAmericano", 19/08/2024',
        "https://www.band.com.br/noticias/silvio-santos-quase-faliu-apos-fraude-bilionaria-no-banco-panamericano-relembre-202408191641",
        "imprensa",
    ),
    (
        "source-02",
        "gz_ajuda.html",
        'Gazeta do Povo, "Ajuda ao Panamericano ameaça império de Silvio Santos" (2010)',
        "https://www.gazetadopovo.com.br/economia/ajuda-ao-panamericano-ameaca-imperio-de-silvio-santos-0d2acjnxahb0cipifgjqfezpq/",
        "imprensa",
    ),
    (
        "source-03",
        "gz_unica.html",
        'Gazeta do Povo, "Resgate era única saída para o Panamericano, diz FGC"',
        "https://www.gazetadopovo.com.br/economia/resgate-era-unica-saida-para-o-panamericano-diz-fgc-0lcn98yru6aftvofpvgjqt1la",
        "imprensa",
    ),
    (
        "source-04",
        "gz_aporte.html",
        'Gazeta do Povo, "Aporte entrou para evitar intervenção no Panamericano, diz FGC"',
        "https://www.gazetadopovo.com.br/economia/aporte-entrou-para-evitar-intervencao-no-panamericano-diz-fgc-09lukuyxhjlpyy6ioxvtj5y6m",
        "imprensa",
    ),
    (
        "source-05",
        "gz_btg.html",
        'Gazeta do Povo, "BTG Pactual não assumiu nenhuma dívida, diz banco sobre Panamericano"',
        "https://www.gazetadopovo.com.br/economia/btg-pactual-nao-assumiu-nenhuma-divida-diz-banco-sobre-panamericano-dbrriyy4fugrmsoyk1vjss2fi/",
        "imprensa",
    ),
    (
        "source-06",
        "gz_erros.html",
        'Gazeta do Povo, "Rombo do Panamericano inclui fraude e erros técnicos"',
        "https://www.gazetadopovo.com.br/economia/rombo-do-panamericano-inclui-fraude-e-erros-tecnicos-dbrriz5syt2h5gr81d95gb232",
        "imprensa",
    ),
    (
        "source-07",
        "gz_vendi.html",
        'Gazeta do Povo, "Vendi o banco, diz Silvio Santos sobre Panamericano"',
        "https://www.gazetadopovo.com.br/economia/vendi-o-banco-diz-silvio-santos-sobre-panamericano-dbrriyqfwvv23yylsedabd2z2/",
        "imprensa",
    ),
    (
        "source-08",
        "gz_caixa.html",
        'Gazeta do Povo, "Caixa perdeu mais de R$ 320 milhões no Panamericano"',
        "https://www.gazetadopovo.com.br/economia/caixa-perdeu-mais-de-r-320-milhoes-no-panamericano-dph7udgb5exwy16hll79ys95a",
        "imprensa",
    ),
    (
        "source-09",
        "exame43.html",
        'Exame, "Panamericano confirma rombo de 4,3 bilhões de reais"',
        "https://exame.com/negocios/panamericano-confirma-rombo-de-4-3-bilhoes-de-reais/",
        "imprensa",
    ),
    (
        "source-10",
        "jb43.html",
        'Jornal do Brasil, "Rombo no Banco PanAmericano chega a R$ 4,3 bilhões", 16/02/2011',
        "https://www.jb.com.br/economia/noticias/2011/02/16/rombo-no-banco-panamericano-chega-a-r-43-bilhoes.html",
        "imprensa",
    ),
    (
        "source-11",
        "istoe_vende.html",
        'IstoÉ Dinheiro, "Silvio Santos vende Panamericano com ajuda do FGC", 01/02/2011',
        "https://istoedinheiro.com.br/silvio-santos-vende-panamericano-com-ajuda-do-fgc",
        "imprensa",
    ),
    (
        "source-12",
        "cestado.html",
        'Correio do Estado, "BTG paga R$ 450 milhões por ações de banco", 01/02/2011',
        "https://correiodoestado.com.br/economia/2011/02/01/btg-paga-r-450-milhoes-por-acoes-de-banco.html",
        "imprensa",
    ),
    (
        "source-13",
        "migalhas.html",
        'Migalhas, "Ex-diretores do banco Panamericano são condenados na Lei do Colarinho Branco", 2018',
        "https://www.migalhas.com.br/quentes/274180/ex-diretores-do-banco-panamericano-sao-condenados-na-lei-do-colarinho-branco",
        "imprensa",
    ),
    (
        "source-14",
        "istoe_cond.html",
        'IstoÉ Dinheiro, "Juiz condena sete ex-diretores do Panamericano", 08/02/2018',
        "https://istoedinheiro.com.br/juiz-condena-sete-ex-diretores-do-panamericano",
        "imprensa",
    ),
    (
        "source-15",
        "moneytimes.html",
        'Money Times, "CVM multa 15 administradores do Panamericano em R$ 53 milhões"',
        "https://www.moneytimes.com.br/cvm-multa-15-administradores-do-panamericano-em-r-53-milhoes/",
        "imprensa",
    ),
    (
        "source-16",
        "infomoney_cvm.html",
        'InfoMoney, "CVM multa Silvio Santos Participações em R$ 38,1 milhões no caso Panamericano"',
        "https://www.infomoney.com.br/?p=689499",
        "imprensa",
    ),
    (
        "source-17",
        "folhape_caixa.html",
        'Folha de Pernambuco, "Caixa vende participação no Banco Pan para o BTG Pactual por R$ 3,7 bilhões"',
        "https://www.folhape.com.br/economia/caixa-vende-participacao-no-banco-pan-para-o-btg-pactual-por-r-37/179108/",
        "imprensa",
    ),
    (
        "source-18",
        "teletime.html",
        'Teletime, "Grupo Silvio Santos aporta R$ 2,5 bi no Banco Panamericano", 09/11/2010',
        "https://teletime.com.br/09/11/2010/grupo-silvio-santos-aporta-r-25-bi-no-banco-panamericano/",
        "imprensa",
    ),
    (
        "source-19",
        "jb_livre.html",
        'Jornal do Brasil, "Sílvio Santos: Estou livre. A televisão não está mais à venda", 01/02/2011',
        "https://www.jb.com.br/economia/noticias/2011/02/01/amp/silvio-santos-estou-livre-a-televisao-nao-esta-mais-a-venda.html",
        "imprensa",
    ),
    (
        "source-20",
        "metropoles.html",
        'Metrópoles, "Fraude no Banco Pan foi maior mácula dos negócios de Silvio Santos"',
        "https://www.metropoles.com/negocios/fraude-no-banco-pan-foi-maior-macula-dos-negocios-de-silvio-santos",
        "imprensa",
    ),
    (
        "source-21",
        "idec.html",
        'Idec, "Rombo no Banco PanAmericano não deve prejudicar consumidor"',
        "https://idec.org.br/em-acao/em-foco/rombo-no-banco-panamericano-nao-deve-prejudicar-consumidor",
        "imprensa/entidade",
    ),
    (
        "source-22",
        "neofeed.html",
        'NeoFeed, "O dia em que Silvio Santos quase quebrou"',
        "https://neofeed.com.br/finde/o-dia-em-que-silvio-santos-quase-quebrou/",
        "imprensa",
    ),
    (
        "source-23",
        "cvm_extrato.pdf",
        "CVM, extrato da sessão de julgamento do PAS CVM 01/2011 (Banco Panamericano), 2018",
        "https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2018/012011_Banco_Panamericanocx.pdf",
        "primária (regulador)",
    ),
]
extra = Path(__file__).with_name("fontes_extra.py")
if extra.exists():
    exec(extra.read_text(), globals())
idx = []
for sid, arq, titulo, url, tipo in FONTES:
    p = SRC / arq
    if not p.exists():
        print("FALTA", arq)
        continue
    ps = paras_pdf(p) if arq.endswith(".pdf") else paras_html(p)
    body = "\n\n".join(f"[{sid}#E{i}] {x}" for i, x in enumerate(ps, 1))
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    hdr = f"# {sid}: {titulo}\n\n- URL: {url}\n- Tipo: {tipo}\n- Baixada em: 2026-12-21 (curl, sem login)\n- sha256 do arquivo baixado: {sha}\n- Texto abaixo: extração automática dos parágrafos; cada parágrafo tem ID.\n\n"  # noqa: E501
    (OUT / f"{sid}.md").write_text(hdr + body + "\n", encoding="utf-8")
    idx.append((sid, titulo, url, tipo, len(ps), sha))
(OUT / "INDICE.md").write_text(
    "# Fontes abertas (ep. 5)\n\n"
    + "\n".join(
        f"- **{s}** [{t}]({u}) — {ty}; {n} parágrafos; sha256 `{h[:16]}…`" for s, t, u, ty, n, h in idx
    )
    + "\n",
    encoding="utf-8",
)
for i in idx:
    print(i[0], i[4], i[1][:70])

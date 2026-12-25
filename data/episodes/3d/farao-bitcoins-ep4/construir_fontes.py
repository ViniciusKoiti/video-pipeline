import hashlib
import html
import re
import sys
from pathlib import Path

SRC = Path("/tmp/ep4fontes")
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)


def paras_from_txt(p):
    return [l.strip() for l in open(p, encoding="utf-8").read().split("\n") if l.strip()]  # noqa: E741


def paras_gazeta(p):
    h = open(p, encoding="utf-8", errors="replace").read()  # noqa: SIM115
    r = []
    for x in re.findall(r"<p[^>]*>(.*?)</p>", h, flags=re.S):
        t = html.unescape(re.sub(r"<[^>]+>", "", x)).strip()
        if len(t) > 40 and not t.startswith("{") and "TURBOPACK" not in t:
            r.append(t)
    return r


def paras_pdf(p):
    t = open(p, encoding="utf-8").read()  # noqa: SIM115
    out = []
    for blk in re.split(r"\n\s*\n", t):
        s = " ".join(l.strip() for l in blk.split("\n") if l.strip())  # noqa: E741
        s = re.sub(r"\s+", " ", s)
        if len(s) > 30:
            out.append(s)
    return out


fontes = [
    (
        "source-01",
        "pf",
        'Polícia Federal (gov.br/pf), "PF desarticula esquema de fraudes bilionárias envolvendo criptomoedas", 25/08/2021',  # noqa: E501
        "https://www.gov.br/pf/pt-br/assuntos/noticias/2021/08/pf-desarticula-esquema-de-fraudes-bilionarias-envolvendo-criptomoedas",
        "primária (nota oficial)",
        paras_from_txt,
    ),
    (
        "source-02",
        "extrato",
        "CVM, voto do relator no PAS CVM 19957.002835/2022-47 (julgado em 29/08/2023; Diário Eletrônico da CVM 25/10/2023)",  # noqa: E501
        "https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2023/SEI_19957002835_2022_47.pdf",
        "primária (decisão do regulador)",
        paras_pdf,
    ),
    (
        "source-03",
        "cvmnews",
        'CVM (gov.br/cvm), "CVM multa em R$ 102 milhões acusados de esquema fraudulento do Faraó das Bitcoins"',  # noqa: E501
        "https://www.gov.br/cvm/pt-br/assuntos/noticias/2023/cvm-multa-em-r-102-milhoes-acusados-de-esquema-fraudulento-do-201cfarao-das-bitcoins201d",
        "primária (nota oficial)",
        paras_from_txt,
    ),
    (
        "source-04",
        "mprj",
        "MPRJ, notícia sobre a condenação de Glaidson (noticiaId=199808)",
        "https://www.mprj.mp.br/web/guest/visualizar?noticiaId=199808",
        "primária (órgão acusador)",
        paras_from_txt,
    ),
    (
        "source-05",
        "tecmundo",
        'TecMundo, "Faraó dos Bitcoins é condenado a 19 anos de prisão por organização criminosa", 08/10/2025',  # noqa: E501
        "https://www.tecmundo.com.br/mercado/407633-farao-dos-bitcoins-e-condenado-a-19-anos-de-prisao-por-organizacao-criminosa.htm",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-06",
        "agorarn",
        'Agora RN (O Globo), "Ex-garçom acusado de montar pirâmide financeira movimentou R$ 38 bilhões em quase 6 anos"',  # noqa: E501
        "https://agorarn.com.br/ultimas/ex-garcom-acusado-de-montar-piramide-financeira-movimentou-r-38-bilhoes-em-quase-6-anos/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-07",
        "bpmoney",
        'BP Money, "Clientela de faraó dos bitcoins vai de motorista a empresários"',
        "https://bpmoney.com.br/negocios/clientela-de-farao-dos-bitcoins-vai-de-motorista-a-empresarios/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-08",
        "bpmoney2",
        "BP Money, apreensão de 591 bitcoins na Operação Kryptos",
        "https://bpmoney.com.br/?p=163080",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-09",
        "tecmundo2",
        'TecMundo, "PF prende suspeito da maior apreensão de bitcoins já realizada", 27/08/2021',
        "https://www.tecmundo.com.br/mercado/223894-pf-prende-suspeito-maior-apreensao-bitcoins-realizada.htm",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-10",
        "band",
        'Band, "Faraó dos Bitcoins e mais 21 são indiciados em relatório final da PF", 23/09/2021',
        "https://www.band.com.br/noticias/exclusivo-pf-conclui-investigacoes-da-operacao-kryptos-16450697",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-11",
        "correio",
        'Correio Braziliense (Agência Estado), "Acusado de rombo de R$ 9 bi, Faraó dos Bitcoins será julgado na terça", 26/08/2023',  # noqa: E501
        "https://www.correiobraziliense.com.br/economia/2023/08/amp/5120208-acusado-de-rombo-de-rs-9-bi-farao-dos-bitcoins-sera-julgado-na-terca.html",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-12",
        "folhape",
        'Folha de Pernambuco (O Globo), "Relatório da CVM conclui que operações de empresa do Faraó dos Bitcoins eram fraudulentas"',  # noqa: E501
        "https://www.folhape.com.br/noticias/relatorio-da-cvm-conclui-que-operacoes-de-empresa-do-farao-dos/255996/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-13",
        "tecnoblog",
        'Tecnoblog, "Novo Egito: GAS Consultoria cria polo de pirâmides com bitcoin em Cabo Frio"',
        "https://tecnoblog.net/490326/novo-egito-gas-consultoria-cria-polo-de-piramides-com-bitcoin-em-cabo-frio/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-14",
        "seudinheiro",
        'Seu Dinheiro, "A pirâmide não era do Egito: Faraó dos Bitcoins é condenado pela CVM", 29/08/2023',
        "https://www.seudinheiro.com/2023/criptomoedas/a-piramide-nao-era-do-egito-farao-dos-bitcoins-e-condenado-pela-cvm-a-pagar-multa-milionaria-ccgg/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-15",
        "infomoney",
        'InfoMoney, "PF apreende veículos de luxo de envolvidos no caso do Faraó do Bitcoin"',
        "https://www.infomoney.com.br/onde-investir/pf-apreende-veiculos-de-luxo-de-envolvidos-no-caso-do-farao-do-bitcoin/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-16",
        "canaltech",
        "Canaltech, prisão do dono da GAS Consultoria",
        "https://canaltech.com.br/seguranca/policia-federal-prende-dono-de-empresa-acusada-de-fraude-bilionaria-com-bitcoins-193774/",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-17",
        "gazeta",
        'Gazeta do Povo, trecho do livro "Queda Livre" (Chico Otavio e Isabela Palmeira)',
        "https://www.gazetadopovo.com.br/ideias/ascensao-queda-faraos-bitcoins-esquema-piramide-enganou-milhares-brasileiros/",
        "imprensa (trecho de livro)",
        paras_gazeta,
    ),
    (
        "source-18",
        "bandpan",
        'Band, "Silvio Santos quase faliu após fraude bilionária no Banco PanAmericano", 19/08/2024',
        "https://www.band.com.br/noticias/silvio-santos-quase-faliu-apos-fraude-bilionaria-no-banco-panamericano-relembre-202408191641",
        "imprensa",
        paras_from_txt,
    ),
    (
        "source-19",
        "gz2",
        'Gazeta do Povo, "Ajuda ao Panamericano ameaça império de Silvio Santos" (2010)',
        "https://www.gazetadopovo.com.br/economia/ajuda-ao-panamericano-ameaca-imperio-de-silvio-santos-0d2acjnxahb0cipifgjqfezpq/",
        "imprensa",
        paras_gazeta,
    ),
    (
        "source-20",
        "metropoles",
        "Metrópoles, operação da PF apreende mais de R$ 150 milhões em criptomoedas, 25/08/2021",
        "https://www.metropoles.com/brasil/operacao-da-pf-apreende-mais-de-r-150-milhoes-em-criptomoedas",
        "imprensa",
        paras_from_txt,
    ),
]
index = []
for sid, f, titulo, url, tipo, fn in fontes:
    ext = SRC / (f + ".txt")
    if f == "extrato":
        ext = SRC / "extrato.txt"
    if fn is paras_gazeta:  # noqa: SIM108
        ps = fn(SRC / (f + ".html"))
    else:
        ps = fn(ext)
    body = "\n\n".join(f"[{sid}#E{i}] {p}" for i, p in enumerate(ps, 1))
    raw = (SRC / (f + ".html")) if (SRC / (f + ".html")).exists() else (SRC / "extrato.pdf")
    sha = hashlib.sha256(raw.read_bytes()).hexdigest()
    hdr = f"# {sid}: {titulo}\n\n- URL: {url}\n- Tipo: {tipo}\n- Baixada em: 2026-12-21 (curl, sem login)\n- sha256 do arquivo baixado: {sha}\n- Texto abaixo: extração automática dos parágrafos; cada parágrafo tem ID.\n\n"  # noqa: E501
    (OUT / f"{sid}.md").write_text(hdr + body + "\n", encoding="utf-8")
    index.append((sid, titulo, url, tipo, len(ps), sha))
(OUT / "INDICE.md").write_text(
    "# Fontes abertas (ep. 4)\n\n"
    + "\n".join(
        f"- **{s}** [{t}]({u}) — {ty}; {n} parágrafos; sha256 `{h[:16]}…`" for s, t, u, ty, n, h in index
    )
    + "\n",
    encoding="utf-8",
)
print(len(index), "fontes")

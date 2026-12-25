"""Escreve facts.json do ep. 5 (Banco Panamericano). Cada citação é conferida por conferir_fatos.py."""

import json
from pathlib import Path


def F(i, text, kind, when, people, why, *ev):
    return {
        "id": i,
        "text": text,
        "kind": kind,
        "when": when,
        "people": people,
        "why_it_matters": why,
        "evidence": [{"excerpt_id": a, "quote": b} for a, b in ev],
    }


facts = [
    F(
        "F01",
        "Silvio Santos morreu em 17/08/2024, aos 93 anos.",
        "context",
        "17/08/2024",
        ["Silvio Santos"],
        "Decide o tempo verbal: o dono do banco é narrado no passado.",
        ("source-01#E3", "Silvio Santos, que morreu neste sábado (17), aos 93 anos"),
    ),
    F(
        "F02",
        "O Panamericano era especializado em leasing e financiamento de carros.",
        "context",
        "2009",
        [],
        "Dá ao espectador a imagem do negócio: carro financiado.",
        ("source-19#E7", "Especializado em leasing e financiamento de carros, o PanAmericano"),
    ),
    F(
        "F03",
        "A fraude foi descoberta em 2010, quando o Banco Central comparou os créditos comprados e vendidos pelo Panamericano com os de outros bancos.",  # noqa: E501
        "turning_point",
        "2010",
        [],
        "É o 'raio-X' do Banco Central: a conta que não bateu.",
        (
            "source-01#E7",
            "quando o Banco Central decidiu comparar os créditos comprados e vendidos pelo PanAmericano com os outros bancos brasileiros",  # noqa: E501
        ),
        ("source-06#E8", "descoberto em setembro pelo BC"),
    ),
    F(
        "F04",
        "Segundo o Banco Central, o banco mantinha no balanço, como ativos, carteiras de crédito já vendidas a outros bancos, e houve duplicação de registros de venda de carteiras; com isso o resultado era inflado.",  # noqa: E501
        "mechanism",
        "2006–2010",
        [],
        "É o truque: vender a carteira e continuar contando o mesmo dinheiro.",
        (
            "source-05#E13",
            "mantinha em seu balanço, como ativos, carteiras de crédito que já haviam sido vendidas a outros bancos. Também houve duplicação de registros de venda de carteiras. Com isso, o resultado do banco era inflado.",  # noqa: E501
        ),
        (
            "source-23#E7",
            "cessão de créditos em duplicidade, recompra de contratos de forma simulada e manipulação de PDD",
        ),
        (
            "source-22#E7",
            "carteiras de créditos vendidas a outras instituições continuaram registradas nos livros da instituição financeira, fazendo parte do ativo",  # noqa: E501
        ),
    ),
    F(
        "F05",
        "Segundo o MPF e o Banco Central, os dados contábeis mostravam lucro e caixa suficiente quando, na realidade, havia prejuízos acumulados; os informes de 2008 a 2010 estavam inflados por receitas inexistentes.",  # noqa: E501
        "mechanism",
        "2008–2010",
        [],
        "Mostra que o 'lucro' era de papel.",
        (
            "source-13#E9",
            "demonstravam que o banco apresentava lucros e dispunha de caixa suficiente para manter em funcionamento regular, quando, na realidade, vinham sendo acumulados prejuízos ao longo do tempo",  # noqa: E501
        ),
        ("source-13#E10", "encontravam-se inflados por receitas inexistentes"),
    ),
    F(
        "F06",
        "Segundo o Banco Central, os indícios de fraude contábil começam em 2006; o banco levantou quase R$ 800 milhões em abertura de capital em novembro de 2007.",  # noqa: E501
        "context",
        "2006–2007",
        [],
        "Mostra que o balanço já estava errado quando o banco foi à Bolsa.",
        (
            "source-08#E3",
            "há indícios de que as fraudes contábeis começaram em 2006. Ainda assim, o Panamericano conseguiu levantar quase R$ 800 milhões em uma abertura de capital (IPO, na sigla em inglês) realizada em novembro de 2007",  # noqa: E501
        ),
        ("source-15#E8", "abriu seu capital com um balanço maquiado"),
        (
            "source-23#E47",
            "elaborar prospecto definitivo de oferta pública inicial de ações com informações relevantes não condizentes com a realidade econômico-financeira da Companhia",  # noqa: E501
        ),
    ),
    F(
        "F07",
        "Em dezembro de 2009 a Caixa Econômica Federal comprou 49% do capital votante e 35% do capital total do Panamericano, por R$ 739,2 milhões (outra fonte diz 35,5%, por R$ 740 milhões, em novembro de 2009).",  # noqa: E501
        "number",
        "dez/2009",
        [],
        "É a sócia estatal: por isso o banco 'não podia quebrar'.",
        (
            "source-05#E15",
            "teve 49% do capital votante e 35% do capital total vendido para o banco estatal Caixa Econômica Federal em dezembro de 2009, por R$ 739,2 milhões",  # noqa: E501
        ),
        (
            "source-08#E2",
            "a Caixa Econômica Federal comprou 35,5% do Panamericano por R$ 740 milhões, em novembro de 2009",
        ),
    ),
    F(
        "F08",
        "A acusação do MPF afirmou que, entre 2007 e 2010, os acusados fraudaram a contabilidade 'melhorando o resultado dos balanços em pelo menos R$ 3,8 bilhões' e receberam mais de R$ 100 milhões em bônus e outros pagamentos irregulares.",  # noqa: E501
        "conflict",
        "2007–2010",
        [],
        "Liga o balanço inflado ao bônus da diretoria (como acusação, não como fato provado).",
        ("source-14#E5", "melhorando o resultado dos balanços em pelo menos R$ 3,8 bilhões"),
    ),
    F(
        "F09",
        "A CVM multou a holding Silvio Santos Participações por orientar administradores e pessoas ligadas ao grupo a receberem remuneração variável contrária à lei e em prejuízo do banco.",  # noqa: E501
        "rule",
        "27/02/2018",
        [],
        "Bônus: a holding do dono foi multada, não só os diretores.",
        (
            "source-23#E46",
            "por orientar os administradores e pessoas ligadas ao Grupo Silvio Santos a receberem remuneração variável contrária à lei e em prejuízo do Banco Panamericano",  # noqa: E501
        ),
    ),
    F(
        "F10",
        "As primeiras informações diziam que o rombo era de R$ 2,5 bilhões; depois, após vistoria do Banco Central, o valor saltou para R$ 4 bilhões.",  # noqa: E501
        "number",
        "2010",
        [],
        "Mostra o buraco crescendo: 2,5 e depois 4.",
        (
            "source-01#E5",
            "As primeiras informações afirmavam que o rombo era de R$ 2,5 bilhões, mas após vistoria do Banco Central, o valor saltou para R$ 4 bilhões.",  # noqa: E501
        ),
        ("source-06#E9", "O buraco não era de R$ 2,5 bilhões. Chegava a R$ 4 bilhões."),
    ),
    F(
        "F11",
        "Em 9/11/2010 o Panamericano informou que o Grupo Silvio Santos faria um aporte de R$ 2,5 bilhões, obtidos em operação com o FGC e garantidos por bens do grupo.",  # noqa: E501
        "turning_point",
        "09/11/2010",
        [],
        "É o fato relevante oficial do resgate.",
        (
            "source-18#E2",
            "decidiu fazer um aporte no valor de R$ 2,5 bilhões, obtidos mediante operação financeira contratada com o FGC – Fundo Garantidor de Créditos, integralmente garantida por bens do patrimônio empresarial do Grupo",  # noqa: E501
        ),
        (
            "source-23#E64",
            "teria aportado R$ 2,5 bilhões mediante contrato firmado com o Fundo Garantidor de Créditos",
        ),
    ),
    F(
        "F12",
        "O FGC emprestou ao Grupo Silvio Santos (não ao banco): prazo de 10 anos, com 3 de carência, e todas as empresas do grupo como garantia; sem o empréstimo, o Banco Central teria de liquidar ou intervir.",  # noqa: E501
        "mechanism",
        "nov/2010",
        [],
        "Explica que o 'resgate' foi um empréstimo com garantia, não presente.",
        (
            "source-04#E7",
            "foi feito com todas as empresas do Grupo Silvio Santos como garantia e um prazo de 10 anos (com três de carência)",  # noqa: E501
        ),
        (
            "source-04#E4",
            "o Banco Central não teria alternativa se não decretar a liquidação ou a intervenção na instituição",  # noqa: E501
        ),
    ),
    F(
        "F13",
        "Silvio Santos deu como garantia todas as 44 empresas da holding.",
        "number",
        "nov/2010",
        ["Silvio Santos"],
        "É o 'império como garantia'.",
        ("source-02#E3", "Silvio Santos deu como garantia do empréstimo todas as 44 empresas da holding."),
    ),
    F(
        "F14",
        "A holding colocou o SBT e a rede de lojas do Baú da Felicidade, entre outras, como garantia; o G1 cita uma emissora de TV e uma fabricante de cosméticos entre as empresas dadas em garantia; a Jequiti é a empresa de cosméticos do grupo.",  # noqa: E501
        "number",
        "nov/2010",
        ["Silvio Santos"],
        "Nomeia o que estava em jogo: SBT, Baú e (por conjunto) Jequiti.",
        (
            "source-19#E7",
            "colocou à disposição empresas como o SBT e a rede de lojas do Baú da Felicidade, entre outras, como garantia",  # noqa: E501
        ),
        (
            "source-05#E14",
            "deu como garantia as empresas do seu grupo, que incluem uma emissora de televisão e uma fabricante de cosméticos",  # noqa: E501
        ),
        ("source-22#E11", "a Jequiti, a empresa de cosméticos do GSS"),
    ),
    F(
        "F15",
        "Segundo o Estadão (IstoÉ Dinheiro), a dívida de Silvio Santos com o FGC era de R$ 4 bilhões, contraída para cobrir dois rombos. Um novo empréstimo foi a única saída depois que se viu que o buraco não era de R$ 2,5 bi.",  # noqa: E501
        "number",
        "nov/2010–jan/2011",
        ["Silvio Santos"],
        "É o 'quase quatro bilhões' do FGC. Fonte única (Estadão), sem o documento do FGC.",
        (
            "source-11#E3",
            "dívida de R$ 4 bilhões que ele contraiu com o Fundo Garantidor de Crédito (FGC) para cobrir dois rombos",  # noqa: E501
        ),
        ("source-06#E9", "A única saída para evitar a liquidação do banco era um novo empréstimo."),
    ),
    F(
        "F16",
        "O rombo total divulgado em 16/02/2011, sobre o balanço de 2010, foi de R$ 4,3 bilhões.",
        "number",
        "16/02/2011",
        [],
        "O número que vai para a tela: R$ 4,3 bi (divulgado em fevereiro de 2011, não em 2010).",
        ("source-10#E3", "No total, o rombo identificado no banco de médio porte foi de R$ 4,3 bilhões."),
        ("source-10#E1", "Rombo no Banco PanAmericano chega a R$ 4,3 bilhões"),
    ),
    F(
        "F17",
        "Na decisão da CVM, a tabela de ajustes soma R$ 4,3 bi: R$ 3,8 bi de inconsistências contábeis (carteira insubsistente 1,6; passivos de cessões não registrados 1,7; provisões 0,5) e R$ 0,5 bi de outros ajustes não relacionados.",  # noqa: E501
        "number",
        "fev/2011",
        [],
        "Mostra de onde vem o 4,3 e que R$ 0,5 bi nem é fraude.",
        ("source-23#E78", "Passivos não registrados de operações de cessão liquidadas/refinanciadas (1,7)"),
        ("source-23#E78", "Subtotal (3,8)"),
        (
            "source-23#E78",
            "Outros ajustes não relacionados Ajustes de marcação a mercado (0,3) Outros ajustes (0,2) Subtotal (0,5) Total (4,3)",  # noqa: E501
        ),
    ),
    F(
        "F18",
        "O Banco Central achou o rombo de R$ 2,5 bi; a divulgação de R$ 4,3 bi veio depois, com a revisão das contas (Deloitte emitiu parecer sobre o exercício de 2010 em 14/02/2011).",  # noqa: E501
        "turning_point",
        "fev/2011",
        [],
        "Dá a data certa do 4,3.",
        ("source-23#E75", "Em 14.02.11, a Deloitte Touche Tohmatsu Auditores Independentes"),
    ),
    F(
        "F19",
        "O BTG Pactual comprou a fatia do Grupo Silvio Santos por R$ 450 milhões (anunciado em 31/01/2011), com 51% das ordinárias; fontes divergem sobre o total do capital (34,64% ou 37,64%).",  # noqa: E501
        "turning_point",
        "31/01/2011",
        ["Silvio Santos"],
        "É a venda do controle.",
        (
            "source-07#E7",
            "a compra foi fechada por R$ 450 milhões. Com o acordo, a instituição passa a deter 34,64% do Panamericano, com 51% das ações ordinárias",  # noqa: E501
        ),
        (
            "source-12#E3",
            "Por R$ 450 milhões, o Banco BTG Pactual fechou acordo para a aquisição da totalidade de ações do Grupo Silvio Santos no Banco PanAmericano S.A.",  # noqa: E501
        ),
    ),
    F(
        "F20",
        "Silvio Santos foi pago em títulos do BTG (R$ 450 milhões), repassou os papéis ao FGC e liquidou a dívida; o restante foi absorvido pelo FGC.",  # noqa: E501
        "mechanism",
        "01/02/2011",
        ["Silvio Santos"],
        "Mostra que os R$ 450 mi foram ao FGC e quem ficou com o resto da conta.",
        (
            "source-11#E5",
            "Silvio não foi pago em dinheiro, mas em recebíveis (títulos) do BTG, de André Esteves, no valor de R$ 450 milhões. Repassou esses papéis para o FGC e liquidou a dívida",  # noqa: E501
        ),
        ("source-11#E3", "O restante será absorvido pelo FGC"),
    ),
    F(
        "F21",
        "Ao fechar a venda, Silvio Santos disse que não tinha mais dívida com o FGC e que a TV, a Jequiti e as Lojas do Baú não estavam mais à venda.",  # noqa: E501
        "turning_point",
        "31/01/2011",
        ["Silvio Santos"],
        "É o que sustenta 'a emissora ficou com ele' sem inventar.",
        (
            "source-05#E7",
            "A televisão (SBT) que vocês queriam comprar, ou que alguém queria comprar, não está mais à venda. A Jequiti não está mais à venda. As Lojas do Baú não estão mais à venda.",  # noqa: E501
        ),
        ("source-05#E6", "O Grupo Silvio Santos não tem mais nenhuma dívida com o Fundo Garantidor"),
    ),
    F(
        "F22",
        "Em 27/02/2018 a CVM aplicou R$ 52,970 milhões em multas no processo do Panamericano: R$ 38,136 milhões à holding Silvio Santos Participações, R$ 500 mil ao banco e R$ 14,334 milhões a ex-executivos; 15 administradores foram condenados e um absolvido.",  # noqa: E501
        "rule",
        "27/02/2018",
        [],
        "Corrige 'R$ 53 mi a 15 administradores': a maior parte da multa foi da holding.",
        (
            "source-16#E4",
            "aplicou R$ 52,970 milhões em multas em um processo administrativo sancionador envolvendo o banco Panamericano (atual Banco Pan), sendo R$ 38,136 milhões à Silvio Santos Participações",  # noqa: E501
        ),
        ("source-15#E7", "condenou hoje 15 administradores do Banco Panamericano"),
        ("source-23#E46", "multa no valor de R$38.136.337,37"),
    ),
    F(
        "F23",
        "Em fevereiro de 2018 a 6ª Vara Federal Criminal de São Paulo condenou sete ex-diretores e dirigentes do banco por crimes contra o sistema financeiro e absolveu dez réus; as defesas disseram que iriam recorrer.",  # noqa: E501
        "rule",
        "07/02/2018",
        [],
        "Os 'condenados' do carimbo final, em primeira instância.",
        (
            "source-14#E3",
            "condenou nesta quarta-feira, 7, sete acusados ligados ao Banco Panamericano por crimes contra o sistema financeiro nacional. O magistrado absolveu 10 réus.",  # noqa: E501
        ),
        (
            "source-13#E5",
            "condenou sete ex-diretores do Banco Panamericano, denunciados pelo MPF por gestão fraudulenta",
        ),
        ("source-16#E15", "as defesas dos acusados informaram ao Estadão/Broadcast que iriam recorrer"),
    ),
    F(
        "F24",
        "O FGC tinha patrimônio líquido de R$ 28 bilhões em novembro de 2010.",
        "number",
        "nov/2010",
        [],
        "Tamanho do cofre na época, para a comparação com o Master.",
        ("source-04#E10", "O patrimônio líquido do FGC é hoje de R$ 28 bilhões"),
    ),
    F(
        "F25",
        "Segundo o FGC, sem o empréstimo o banco poderia sofrer intervenção e o fundo teria de cobrir cerca de R$ 2,2 bilhões em depósitos garantidos.",  # noqa: E501
        "context",
        "10/11/2010",
        [],
        "Explica por que o FGC preferiu emprestar.",
        ("source-04#E5", "Seria da ordem de R$ 2,2 bilhões, aproximadamente"),
    ),
]

lacunas = [
    {
        "id": "L01",
        "pergunta": "O FGC emprestou 'quase quatro bilhões'?",
        "estado": "PARCIAL. A fonte aberta do FGC/BC não está disponível (o site do FGC devolveu 403). O fato relevante e a CVM confirmam R$ 2,5 bi em 9/11/2010. Os R$ 4 bi vêm do Estadão (IstoÉ Dinheiro e Gazeta do Povo). R$ 3,8 bi é o que o BTG pagaria ao FGC até 2028, e também o subtotal de inconsistências da CVM; não é o valor emprestado.",  # noqa: E501
        "decisao_no_roteiro": "A fala diz 'a dívida chegou a cerca de quatro bilhões' (F15, só o Estadão; sem 'segundo a imprensa' na fala por tempo) e 2,5 bi no empréstimo (F11). Fica como ponto fraco para o dono decidir.",  # noqa: E501
    },
    {
        "id": "L02",
        "pergunta": "'O rombo de 2010 foi contido antes de secar o cofre do FGC'.",
        "estado": "SEM FONTE. O FGC tinha R$ 28 bi (F24) e a perda estimada do FGC foi de cerca de R$ 3,5 bi se o BTG quitasse logo (IstoÉ/Estadão, hipótese). Nenhuma fonte fala em cofre 'seco' ou 'contido'.",  # noqa: E501
        "decisao_no_roteiro": "Sai. Entra a comparação com números: 'No Master, o FGC pagou uns 50 bi; aqui, a dívida chegou a cerca de 4 bi.'",  # noqa: E501
    },
    {
        "id": "L03",
        "pergunta": "Silvio 'conseguiu salvar a emissora'.",
        "estado": "SEM FONTE como afirmação. Há a fala dele (F21): a TV não estava mais à venda.",
        "decisao_no_roteiro": "Fora da fala por tempo (só em F21). A fala não diz que ele 'salvou' o SBT.",
    },
    {
        "id": "L04",
        "pergunta": "'Quase arrancou o SBT' / venda do SBT.",
        "estado": "CONTRADITO. Foi garantia de empréstimo (F13, F14), não venda. O FGC deixou para vender o SBT por último (Gazeta, source-03#E3: 'poderá vender o SBT no último dos dez anos').",  # noqa: E501
        "decisao_no_roteiro": "A fala diz 'pôs o SBT e o resto do grupo como garantia' e, depois, 'deu como garantia as quarenta e quatro empresas do grupo, incluindo o SBT e o Baú'.",  # noqa: E501
    },
    {
        "id": "L05",
        "pergunta": "Data do R$ 4,3 bi.",
        "estado": "CONFIRMADO: divulgado em 16/02/2011 sobre o balanço de 2010 (F16). A tabela da CVM mostra R$ 3,8 bi de inconsistências + R$ 0,5 bi de ajustes não relacionados (F17). O NeoFeed diz 'em outubro' (erro); a InfoMoney diz 'setembro de 2011' (erro de ano).",  # noqa: E501
        "decisao_no_roteiro": "Fala: 'em fevereiro de 2011, o buraco chegou a 4,3 bilhões'.",
    },
    {
        "id": "L06",
        "pergunta": "'R$ 50 bi' do Banco Master.",
        "estado": "LACUNA ABERTA. Nenhuma das 22 fontes abertas lidas traz R$ 50 bi para o Master (a única 'R$ 50 bi' que aparece, em source-15#E43, é da Raízen e não tem relação). O ep. 1 publicado diz 'uns R$ 47 bilhões' (R$ 40,6 bi + R$ 6,3 bi do Will Bank, FGC, 17/01/2026 e 05/03/2026; storyboard: 'valor apurado R$ 46,9 bi'); R$ 50 bi seria o depósito aproximado (F2 do ep. 1: R$ 58,46 bi em mar/2025) ou 'quase 50'. Não consegui abrir os PDFs do FGC (HTTP 403). Nenhuma fonte desta apuração sustenta o número; ele depende do ep. 1 e do dono.",  # noqa: E501
        "decisao_no_roteiro": "Decisão do dono em 21/12/2026: o Master vai com R$ 50 bi, como no roteiro original (fala 'uns cinquenta bilhões', tela '~R$ 50 BI'). O ep. 1 não foi alterado e continua com R$ 47 bi.",  # noqa: E501
    },
    {
        "id": "L07",
        "pergunta": "Caixa: 35% ou 49%?",
        "estado": "OS DOIS NÚMEROS ESTÃO CERTOS e medem coisas diferentes: 49% do capital COM VOTO e 35% do capital TOTAL (G1, dez/2009, R$ 739,2 mi). Gazeta: 35,5% por R$ 740 mi em nov/2009. Depois ficou com 36,56% do total.",  # noqa: E501
        "decisao_no_roteiro": "A fala diz 'vendeu cerca de trinta e cinco por cento para a Caixa'.",
    },
    {
        "id": "L08",
        "pergunta": "Multa da CVM de 'R$ 53 mi a 15 administradores'.",
        "estado": "AJUSTADO: R$ 52,97 mi no processo todo; R$ 38,1 mi foram da holding de Silvio Santos; R$ 14,3 mi dos ex-executivos; 15 condenados (F22). Não entra na fala.",  # noqa: E501
        "decisao_no_roteiro": "Só vai ao relatório e à nota da descrição.",
    },
    {
        "id": "L09",
        "pergunta": "Recursos das condenações de 2018 e situação atual.",
        "estado": "NÃO VERIFICADO. Busca não achou decisão de apelação (TRF3). O CRSFN manteve a punição da CVM a Palladino por insider trading, outro processo.",  # noqa: E501
        "decisao_no_roteiro": "Fala diz 'em primeira instância, em 2018'.",
    },
    {
        "id": "L10",
        "pergunta": "'Bateu recorde de lucro todo ano'.",
        "estado": "SEM FONTE.",
        "decisao_no_roteiro": "Sai. Fica 'mostrava lucro' (F05).",
    },
    {
        "id": "L11",
        "pergunta": "'Financiava carros e empréstimos no Brasil inteiro'.",
        "estado": "PARCIAL: leasing e financiamento de carros (F02); 'Brasil inteiro' sem fonte.",
        "decisao_no_roteiro": "Fala: 'financiava carros'.",
    },
    {
        "id": "L12",
        "pergunta": "Jequiti dada em garantia, nominalmente.",
        "estado": "POR CONJUNTO: 44 empresas da holding (F13), fabricante de cosméticos citada (F14) e Jequiti é do grupo. Nenhuma fonte aberta lista 'Jequiti' como garantia pelo nome.",  # noqa: E501
        "decisao_no_roteiro": "A fala diz 'as 44 empresas do grupo, incluindo o SBT e o Baú'; a Jequiti aparece só na tela como parte do grupo.",  # noqa: E501
    },
    {
        "id": "L13",
        "pergunta": "O som do cofre do ep. 1: origem e licença.",
        "estado": "VER entrega/licencas.md.",
        "decisao_no_roteiro": "Se não houver origem registrada, fica de fora.",
    },
]
out = {
    "episode_id": "banco-panamericano-ep5",
    "language": "pt-BR",
    "gerado_em": "2026-12-21",
    "como_ler": "Fatos F.. com citação literal conferida por conferir_fatos.py contra fontes/source-NN.md (texto extraído das páginas baixadas em 21/12/2026). Lacunas L.. dizem o que não foi confirmado.",  # noqa: E501
    "facts": facts,
    "lacunas": lacunas,
    "open_questions": [],
}
Path(__file__).with_name("facts.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(len(facts), "fatos", len(lacunas), "lacunas")

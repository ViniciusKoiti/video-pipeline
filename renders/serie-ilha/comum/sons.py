"""Efeitos de cada bloco: (som do SFX Kit ou @gerado, instante em s, ganho[, duração dos gerados])."""


def efeitos(nome, m, ini, longo, dur):
    s = []

    def p(som, quando, ganho, *resto):
        s.append((som, quando, ganho, *resto))

    corte = lambda k: p("whoosh-medium-soft", ini[k] - 0.3, 0.13)  # noqa: E731
    if nome == "abertura":
        p("foley-wood-slide", 0.15, 0.24)
        p("notification-failure-low", m["vazio"] + 0.1, 0.16)
        p("foley-paper-touch", m["caderneta"] - 0.05, 0.22)
        p("pop-large-in", m["caderneta"] + 0.25, 0.14)
        p("impact-deep-soft", m["quebrar"], 0.24)
        p("reverse-whoosh-long-soft", ini["b"] - 0.75, 0.2)
        for k in "PSLCK":
            p("pop-small-in", m[k], 0.16)
        p("pop-medium-in", m["par"], 0.16)
        p("shimmer-short-soft", m["par"] + 0.35, 0.14)
    if nome == "cap3":
        p("click-latch-medium", m["mexeu"], 0.18)
        corte("b")
        for j in range(5):
            p("money-coins-pour" if j == 0 else "money-coin-drop", m["guardar"] - 0.2 + j * 0.45, 0.17)
        p("foley-wood-slide", m["tranca"] - 0.1, 0.24)
        p("mechanical-lock-heavy", m["tranca"] + 0.35, 0.22)
        p("writing-pen-write", m["anota"], 0.22)
        p("writing-pen-write", m["cada"] - 0.2, 0.18)
        corte("c")
        p("pop-medium-in", m["pede"] + 0.1, 0.16)
        p("notification-failure-knock", m["nao"] + 0.1, 0.14)
        p("writing-pen-draw", m["anota2"], 0.34)
        p("writing-scribble", m["anota2"] + 0.35, 0.2)
        p("pop-large-in", m["anota2"] + 0.6, 0.18)
        p("writing-pen-tick", m["pagar"], 0.24)
        for j in range(3):
            p("pop-small-in", m["anotacoes"] - 0.7 + j * 0.35, 0.14)
        corte("d")
        p("shimmer-short-bright", m["duzentas"], 0.14)
        p("data-countup-medium", m["trezentas"] - 0.25, 0.2)
        p("shimmer-medium-bright", m["trezentas"] + 0.3, 0.18)
        p("shimmer-short-sparkle", m["extra"], 0.16)
        p("whoosh-medium-soft", longo + 0.05, 0.13)
        p("tone-ding-mid", m["adivinha"], 0.12)
    if nome == "cap4":
        p("shimmer-medium-sparkle", m["pedra0"], 0.18)
        corte("b")
        p("shimmer-short-bright", m["pedra"], 0.2)
        p("click-tap-firm", m["fome"] - 0.5, 0.3)
        p("click-tap-firm", m["fome"] - 0.2, 0.3)
        p("click-snap-medium", m["casa"] - 0.25, 0.24)
        p("shimmer-long-sparkle", m["atencao"] - 0.2, 0.2)
        corte("c")
        for j, k in enumerate(("vinte", "quarenta", "oitenta", "cento"), 1):
            p("whoosh-fast-soft", m[k] - 0.45, 0.12)
            p(f"tone-step-{j}", m[k] + 0.05, 0.22)
            p("writing-pen-tick", m[k] + 0.2, 0.18)
        corte("d")
        p("shimmer-short-soft", m["todo"], 0.14)
        p("transform-inflate", m["proximo"] - 0.2, 0.2)
        p("pop-large-bubble", m["bolha"], 0.2)
        p("whoosh-medium-soft", longo + 0.05, 0.13)
        p("notification-alert-soft", m["guardiao"], 0.14)
    if nome == "cap5":
        p("foley-wood-slide", m["juros0"] - 0.1, 0.2)
        corte("b")
        p("props-shop-bell", m["guardiao"] + 0.1, 0.26)
        p("props-shop-bell", m["guardiao"] + 0.65, 0.2)
        p("mechanical-ratchet-heavy", m["sobe"] - 0.1, 0.24)
        p("data-countup-short", m["sobe"] + 0.15, 0.16)
        p("notification-error-soft", m["caro"], 0.12)
        p("money-coin-stack", m["render"], 0.18)
        corte("c")
        for j in range(3):
            p("notification-failure-knock", m["ninguem"] - 0.1 + j * 0.45, 0.15)
        p("transform-deflate", m["despenca"], 0.28)
        p("data-decrease-medium", m["despenca"] + 0.15, 0.18)
        p("impact-medium-firm", m["inteira"], 0.2)
        corte("d")
        p("foley-wood-touch", m["freia"], 0.24)
        p("transform-shrink", m["esfria"], 0.18)
        p("tone-ding-low", m["real"], 0.16)
        p("pop-medium-out", m["euforia"], 0.18)
        p("whoosh-medium-soft", longo + 0.05, 0.13)
        p("@passos", m["correu"] - 0.2, 0.2, 1.6)
    if nome == "cap6":
        p("props-drip", 0.15, 0.2)
        p("@passos", 0.3, 0.1, 2.6)
        corte("b")
        p("notification-failure-deflate", m["consegue"] + 0.3, 0.14)
        p("@cochicho", m["noticia"] - 0.2, 0.2, ini["c"] - m["noticia"] - 0.1)
        corte("c")
        p("@passos", ini["c"] - 0.15, 0.3, 2.2)
        p("click-latch-firm", m["primeiro"] - 0.1, 0.24)
        quando, passo = m["primeiro"] + 0.15, 0.5
        while quando < ini["d"] - 0.6:
            p("money-coin-drop", quando, 0.15)
            quando, passo = quando + passo, max(0.12, passo * 0.84)
        p("money-coins-pour", m["pilha"], 0.16)
        # 6.4: silêncio antes da conta
        p("impact-deep-soft", ini["d"] - 0.55, 0.3)
        p("writing-pen-tick", m["trezentas"], 0.2)
        p("data-countup-short", m["duzentas"] - 0.1, 0.12)
        p("impact-heavy-firm", m["faltam"] + 0.05, 0.28)
        p("notification-failure-pluck", m["divida"] + 0.35, 0.18)
        p("reverse-whoosh-medium-soft", ini["e"] - 0.6, 0.18)
        p("foley-paper-touch", m["caderneta"], 0.24)
        p("whoosh-medium-soft", longo + 0.05, 0.13)
        p("foley-wood-slide", ini["f"] + 0.35, 0.22)
        p("impact-light-firm", ini["f"] + 0.95, 0.22)
        p("shimmer-short-sparkle", m["segue"] - 0.1, 0.12)
    if nome == "fecho":
        p("shimmer-long-soft", 0.1, 0.14)
        p("pop-medium-in", m["momento"], 0.14)
        p("pop-medium-in", m["escreve"], 0.14)
        p("notification-success-warm", m["inscreve"], 0.16)
    if nome in ("cap3", "cap4", "cap5"):
        p("shimmer-short-sparkle", m["segue"] - 0.1, 0.12)
    return s

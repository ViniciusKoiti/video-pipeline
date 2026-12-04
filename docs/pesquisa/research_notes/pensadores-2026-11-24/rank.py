import statistics as st
import sys
import unicodedata


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


T = {
    "Jung": ["jung"],
    "Nietzsche": ["nietzsche"],
    "Schopenhauer": ["schopenhauer"],
    "Dostoiévski": ["dostoi", "dostoy", "dostoev"],
    "Montaigne": ["montaigne"],
    "Kierkegaard": ["kierkegaard"],
    "Sêneca": ["seneca"],
    "Marco Aurélio": ["marco aurelio", "marcus aurelius"],
    "Epicteto": ["epicteto", "epictetus"],
    "Estoicismo": ["estoic", "stoic"],
    "Camus": ["camus"],
    "Sartre": ["sartre"],
    "Freud": ["freud"],
    "Maquiavel": ["maquiavel", "machiavel"],
    "Huxley": ["huxley"],
    "Orwell": ["orwell"],
    "Bonhoeffer": ["bonhoeffer"],
    "Tolstói": ["tolstoi", "tolstoy", "tolstoj"],
    "Kafka": ["kafka"],
    "Platão": ["platao", "plato"],
    "Sócrates": ["socrates"],
    "Aristóteles": ["aristoteles", "aristotle"],
    "Buda/budismo": ["buda", "budis", "buddh"],
    "Alan Watts": ["alan watts"],
    "Musashi": ["musashi"],
    "Sun Tzu": ["sun tzu"],
    "Spinoza": ["spinoza", "espinosa"],
    "Pessoa": ["fernando pessoa"],
    "Heidegger": ["heidegger"],
    "Byung-Chul Han": ["byung", "chul han"],
    "Bauman": ["bauman"],
    "Frankl": ["frankl"],
    "Lao Tsé/Tao": ["lao", "tao "],
    "Epicuro": ["epicuro", "epicurus"],
    "Diógenes": ["diogenes"],
    "Cioran": ["cioran"],
    "Pascal": ["pascal"],
    "Hesse": ["hesse"],
    "Robert Greene": ["robert greene"],
    "Dunning-Kruger": ["dunning"],
    "Clarice": ["clarice"],
    "Machado": ["machado de assis"],
    "Spengler": ["spengler"],
}
for f in sys.argv[1:]:
    rows = []
    with open(f) as arq:
        for linha in arq:
            p = linha.rstrip("\n").split("\\t")
            if len(p) < 5 or p[2] in ("NA", "None", ""):
                continue
            dur = float(p[3]) if p[3] not in ("NA", "None", "") else 0
            if dur < 300 or int(p[2]) == 0:
                continue
            rows.append((int(p[0]), int(p[2]), p[4]))
    med = st.median([r[1] for r in rows])
    recent = [r for r in rows if r[0] <= 40]
    mr = st.median([r[1] for r in recent])
    print(f"\n### {f.split('/')[-1]}  longos={len(rows)} mediana={med:,.0f}  mediana_40_recentes={mr:,.0f}")
    out = []
    for k, keys in T.items():
        v = [r for r in rows if any(x in norm(r[2]) for x in keys)]
        if not v:
            continue
        vs = [r[1] for r in v]
        out.append((st.median(vs) / med, k, len(v), st.median(vs), max(vs), sum(1 for r in v if r[0] <= 40)))
    for x in sorted(out, reverse=True):
        print(f"{x[1]:16} n={x[2]:3} recentes={x[5]:2} mediana={x[3]:>9,.0f} ({x[0]:.1f}x)  max={x[4]:,}")

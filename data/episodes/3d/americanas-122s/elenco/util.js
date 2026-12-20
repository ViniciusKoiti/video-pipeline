// Contas comuns da cena: tudo sai de t, sem relógio nem estado entre quadros.
export const L = 1080, A = 1920, FPS = 30;
export const rad = (g) => (g * Math.PI) / 180;
export const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const suave = (k) => k * k * (3 - 2 * k);
export const suave3 = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
export const voltar = (k) => 1 + 2.70158 * Math.pow(k - 1, 3) + 1.70158 * Math.pow(k - 1, 2);
export const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const entre = (t, t0, t1) => lim((t - t0) / (t1 - t0));
export const pulso = (t, t0, d) => (t >= t0 && t < t0 + d ? Math.sin((Math.PI * (t - t0)) / d) : 0);
export const mod = (a, b) => ((a % b) + b) % b;
// ruído lento e contínuo (soma de senos), para o corpo nunca congelar
export const ruido = (t, semente = 0) => (Math.sin(t * 1.31 + semente * 2.1) + Math.sin(t * 2.17 + semente * 5.3) * 0.6 + Math.sin(t * 3.71 + semente * 1.7) * 0.3) / 1.9;
export const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "");

const mistura = (a, b, k) => {
  if (typeof a === "number") return lerp(a, b, k);
  if (Array.isArray(a)) return a.map((x, i) => mistura(x, b[i], k));
  if (a && typeof a === "object") {
    const r = {};
    for (const c of new Set([...Object.keys(a), ...Object.keys(b)])) r[c] = mistura(a[c] ?? 0, b[c] ?? 0, k);
    return r;
  }
  return k < 0.5 ? a : b;
};
// quadros-chave: [[t, valor], ...]; valor pode ser número, lista ou objeto de números
export function chave(t, lista, curva = suave) {
  if (t <= lista[0][0]) return mistura(lista[0][1], lista[0][1], 0);
  for (let i = 1; i < lista.length; i++) {
    if (t <= lista[i][0]) return mistura(lista[i - 1][1], lista[i][1], curva(entre(t, lista[i - 1][0], lista[i][0])));
  }
  return mistura(lista.at(-1)[1], lista.at(-1)[1], 0);
}

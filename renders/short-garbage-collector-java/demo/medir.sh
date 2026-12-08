#!/usr/bin/env bash
# Mede o servico sintetico de Demo.java com G1 e com ZGC no mesmo heap (Short "como funciona o garbage collector").
# 15 rodadas; em cada uma os dois coletores rodam em processos novos, alternando quem vai primeiro.
# Antes de cada rodada roda cpu_probe() (maquina limitada = medida invalida); espera a sonda abaixo de 0,12 s.
# As paradas saem do -Xlog (linhas "Pause", dentro da janela medida). Log de cada execucao em logs/.
# Uso: bash medir.sh (grava resultado.txt e medir.err)
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"
mkdir -p logs
exec > resultado.txt 2> medir.err
RODADAS=${RODADAS:-15}
JAVA=${JAVA:-java}
# 2 GiB: na calibracao com 1 GiB o G1 registrou "Evacuation Failure", ou seja, heap sem folga para a carga.
HEAP=${HEAP:-2g}
RAIZ=$(cd ../../.. && pwd)
SONDA=${SONDA:-$RAIZ/.venv/bin/python}
CPU=$(grep -m1 "model name" /proc/cpuinfo | sed 's/.*: //')
MEM=$(awk '/^MemTotal/ {printf "%.1f GiB", $2/1048576}' /proc/meminfo)
THP=$(sed -E 's/.*\[(.*)\].*/\1/' /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null || echo desconhecido)
SHMEM=$(sed -E 's/.*\[(.*)\].*/\1/' /sys/kernel/mm/transparent_hugepage/shmem_enabled 2>/dev/null || echo desconhecido)
VERS=$($JAVA -version 2>&1 | head -1)
echo "# $(date -Iseconds) | $VERS | $CPU | $(nproc) processadores visiveis | memoria $MEM | huge pages transparentes: enabled=$THP shmem=$SHMEM"
echo "# heap -Xms$HEAP -Xmx$HEAP -XX:+AlwaysPreTouch nos dois | cache de 300000 entradas de 1 KB vivo, 4 trocadas por requisicao | 200 blocos de 1 KB alocados por requisicao | 2000 requisicoes/s em 4 threads, latencia contada do horario marcado | 5 s de aquecimento + 15 s medidos | sem rede nem banco | sonda abaixo de ${LIVRE:-0.12} s antes de cada rodada, pausa de ${PAUSA:-10} s | $RODADAS rodadas"
estat() {
  printf '%s\n' "$@" | sort -g | awk '{a[NR]=$1} END{m=(NR%2)?a[(NR+1)/2]:(a[NR/2]+a[NR/2+1])/2; printf "mediana=%s minimo=%s maximo=%s", m, a[1], a[NR]}'
}
sonda() { (cd "$RAIZ" && "$SONDA" -c "from app.pipeline.bench.runner import cpu_probe; print(f'{cpu_probe():.3f}')"); }
# paradas LOG INICIO FIM: quantas linhas "Pause" cairam na janela, mediana, maior e soma das duracoes.
paradas() {
  awk -v ini="$2" -v fim="$3" '/Pause/ && $NF ~ /ms$/ {t=$1; gsub(/[^0-9.]/,"",t); if (t+0>=ini && t+0<=fim) {v=$NF; sub(/ms$/,"",v); print v}}' "$1" |
    sort -g | awk '{a[NR]=$1; s+=$1} END{ if (NR==0) {print "paradas=0 parada_mediana_ms=0 parada_max_ms=0 parada_total_ms=0"} else {m=(NR%2)?a[(NR+1)/2]:(a[NR/2]+a[NR/2+1])/2; printf "paradas=%d parada_mediana_ms=%.3f parada_max_ms=%.3f parada_total_ms=%.3f\n", NR, m, a[NR], s}}'
}
contar() {
  awk -v ini="$2" -v fim="$3" -v alvo="$4" 'index($0, alvo) {t=$1; gsub(/[^0-9.]/,"",t); if (t+0>=ini && t+0<=fim) n++} END{print n+0}' "$1"
}
campo() { echo "$1" | sed -E "s/.*(^| )$2=([0-9.]+).*/\2/"; }
CHAVES="mediana_ms p99_ms p999_ms maximo_ms cpu_s paradas parada_mediana_ms parada_max_ms parada_total_ms pausas_full esperas_alocacao"
declare -A valores
for r in $(seq 1 "$RODADAS"); do
  [ "$r" = 1 ] || sleep "${PAUSA:-10}"
  limite=$(( $(date +%s) + 300 ))
  p=$(sonda)
  while awk -v p="$p" -v l="${LIVRE:-0.12}" 'BEGIN{exit !(p >= l)}'; do
    if [ "$(date +%s)" -ge "$limite" ]; then
      echo "## abortado na rodada=$r: cpu_probe=$p acima de ${LIVRE:-0.12} s por 5 minutos (maquina limitada); medida invalida" >&2
      exit 3
    fi
    sleep 10; p=$(sonda)
  done
  if [ $(( r % 2 )) = 1 ]; then ordem="g1 zgc"; else ordem="zgc g1"; fi
  for c in $ordem; do
    if [ "$c" = g1 ]; then flag=-XX:+UseG1GC; else flag=-XX:+UseZGC; fi
    log="logs/$c-rodada$r.log"
    linha=$($JAVA -Xms"$HEAP" -Xmx"$HEAP" -XX:+AlwaysPreTouch "$flag" "-Xlog:gc,gc+phases=info:file=$log:uptime" Demo.java "$c")
    ini=$(campo "$linha" inicio_s); fim=$(campo "$linha" fim_s)
    linha="$linha $(paradas "$log" "$ini" "$fim") pausas_full=$(contar "$log" "$ini" "$fim" "Pause Full") esperas_alocacao=$(contar "$log" "$ini" "$fim" "Allocation Stall")"
    echo "rodada=$r cpu_probe=$p $linha"
    for k in $CHAVES; do
      valores[$c-$k]="${valores[$c-$k]:-} $(campo "$linha" "$k")"
    done
  done
done
echo "## cpu_probe ao fim: $(sonda)"
for c in g1 zgc; do
  for k in $CHAVES; do
    # shellcheck disable=SC2086
    echo "## resumo $c $k $(estat ${valores[$c-$k]})"
  done
done

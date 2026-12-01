"""Figura 11.2: três comportamentos de memória medidos com tracemalloc.

Cada cenário processa 300 eventos de cerca de 1 KB e registra, depois de cada
evento, a memória rastreada pelo tracemalloc (acima da linha de base):
  pico temporário   - entre os eventos 100 e 129, uma lista auxiliar de 400
                      eventos existe e depois é descartada;
  retenção indevida - um histórico sem limite guarda todos os eventos;
  histórico limitado - um deque(maxlen=100) guarda só os 100 últimos.
O tracemalloc conta os blocos alocados pelo Python, não a memória do processo.
"""
import tracemalloc
from array import array
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N_EVENTOS = 300

def evento(i):
    return f"evento-{i:06d};" + "x" * 1000

def mede(cenario):
    curva = array("d", bytes(8 * N_EVENTOS))  # pré-alocada: não entra na medição
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    cenario(base, curva)
    tracemalloc.stop()
    return curva

def pico_temporario(base, curva):
    auxiliar = None
    for i in range(N_EVENTOS):
        e = evento(i)
        if i == 100:
            auxiliar = [evento(j) for j in range(400)]
        if i == 130:
            auxiliar = None
        curva[i] = (tracemalloc.get_traced_memory()[0] - base) / 1024

def retencao(base, curva):
    historico = []
    for i in range(N_EVENTOS):
        historico.append(evento(i))
        curva[i] = (tracemalloc.get_traced_memory()[0] - base) / 1024

def limitado(base, curva):
    historico = deque(maxlen=100)
    for i in range(N_EVENTOS):
        historico.append(evento(i))
        curva[i] = (tracemalloc.get_traced_memory()[0] - base) / 1024

if __name__ == "__main__":
    curvas = {"Pico temporário": mede(pico_temporario),
              "Retenção indevida (histórico sem limite)": mede(retencao),
              "Histórico limitado (deque, maxlen=100)": mede(limitado)}
    for nome, c in curvas.items():
        print(f"{nome:42s} evento 50: {c[50]:6.0f} KiB  evento 115: {c[115]:6.0f} KiB"
              f"  evento 299: {c[299]:6.0f} KiB  máximo: {max(c):6.0f} KiB")

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(1400 / 200, 760 / 200), dpi=200)
    estilos = {"Pico temporário": ("-", "#888888", 2.2),
               "Retenção indevida (histórico sem limite)": ("--", "black", 2.0),
               "Histórico limitado (deque, maxlen=100)": (":", "black", 2.2)}
    for nome, c in curvas.items():
        ls, cor, lw = estilos[nome]
        ax.plot(range(N_EVENTOS), c, ls, color=cor, linewidth=lw, label=nome)
    ax.set_title("Três Comportamentos de Memória (medidos com tracemalloc)",
                 fontsize=11, fontweight="bold")
    ax.set_xlabel("Eventos processados")
    ax.set_ylabel("Memória rastreada (KiB)")
    ax.grid(True, color="#dddddd", linewidth=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig("figura_11_2.png", dpi=200)

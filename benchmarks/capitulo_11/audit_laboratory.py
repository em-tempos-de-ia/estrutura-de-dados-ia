import copy
import cProfile
import platform
import pstats
import random
import statistics
import time
from collections import deque

# --- CÓDIGO DA IA (com armadilhas de desempenho) ---
def processar_pedidos_ia(pedidos, clientes_vip):
    resultados = []
    # ERRO 1: clientes_vip é uma LISTA — 'in' nela dentro do laço é O(m) -> total O(n*m)
    for pedido in pedidos:
        if pedido['cliente_id'] in clientes_vip:
            pedido['desconto'] = 0.15

        # ERRO 2: concatenação em laço pode copiar a string a cada passo -> até O(k²)
        resumo = ""
        for item in pedido['itens']:
            resumo += item + "; "
        pedido['resumo'] = resumo

        # ERRO 3: inserção no início de uma lista dinâmica -> O(n) a cada passo!
        resultados.insert(0, pedido)

    return resultados

# --- GERADOR DE DADOS DE ESTRESSE ---
def gerar_dados_estresse(n_pedidos, n_vips, semente=42):
    rng = random.Random(semente)  # semente fixa: os mesmos dados a cada execução
    vips = [f"VIP-{i}" for i in range(n_vips)]
    pedidos = [
        {
            'id': i,
            'cliente_id': f"VIP-{rng.randint(0, n_vips * 2)}",
            'itens': [f"Item-{j}" for j in range(10)]
        }
        for i in range(n_pedidos)
    ]
    return pedidos, vips

# --- DIAGNÓSTICO: cProfile sobre o código da IA ---
def diagnosticar(pedidos, vips):
    print("Iniciando profiling do código da IA...")
    profiler = cProfile.Profile()
    profiler.enable()
    processar_pedidos_ia(pedidos, vips)
    profiler.disable()

    stats = pstats.Stats(profiler).strip_dirs().sort_stats('cumtime')
    stats.print_stats(10)  # exibe as 10 funções mais custosas

# --- CÓDIGO REFATORADO PELO PROGRAMADOR-AUDITOR ---
def processar_pedidos_auditor(pedidos, clientes_vip):
    # SOLUÇÃO 1: converte lista de VIPs para set -> busca O(1) em média
    vips_set = set(clientes_vip)

    # SOLUÇÃO 3: usa deque para inserções O(1) no início
    resultados = deque()

    for pedido in pedidos:
        if pedido['cliente_id'] in vips_set:  # O(1) em média
            pedido['desconto'] = 0.15

        # SOLUÇÃO 2: join monta a string de uma vez -> O(k); sem itens, resumo vazio
        itens = pedido['itens']
        pedido['resumo'] = "; ".join(itens) + "; " if itens else ""

        resultados.appendleft(pedido)  # O(1) no deque

    return list(resultados)

# --- COMPARAÇÃO: mesma entrada intacta a cada rodada, aquecimento descartado ---
def medir(funcao, pedidos, vips, aquecimento=3, rodadas=10):
    tempos = []
    for rodada in range(aquecimento + rodadas):
        entrada = copy.deepcopy(pedidos)  # cópia feita fora do trecho medido
        inicio = time.perf_counter()
        funcao(entrada, vips)
        fim = time.perf_counter()
        if rodada >= aquecimento:
            tempos.append((fim - inicio) * 1000)  # ms
    return statistics.median(tempos), min(tempos), max(tempos)

def mesmo_resultado(pedidos, vips):
    return (processar_pedidos_ia(copy.deepcopy(pedidos), vips)
            == processar_pedidos_auditor(copy.deepcopy(pedidos), vips))

if __name__ == "__main__":
    pedidos, vips = gerar_dados_estresse(n_pedidos=20000, n_vips=5000)
    diagnosticar(copy.deepcopy(pedidos), vips)

    extremos = [{'id': 0, 'cliente_id': 'VIP-0', 'itens': []},
                {'id': 1, 'cliente_id': 'VIP-9', 'itens': ['Item-0']}]
    print(f"Mesmo resultado, 20.000 pedidos: {mesmo_resultado(pedidos, vips)}")
    print(f"Mesmo resultado, pedidos com 0 e 1 item: {mesmo_resultado(extremos, vips)}")

    print(f"Python {platform.python_version()}; mediana (mín.-máx.) de 10 rodadas, "
          f"após 3 de aquecimento")
    for nome, funcao in (("Código da IA", processar_pedidos_ia),
                         ("Código do auditor", processar_pedidos_auditor)):
        mediana, menor, maior = medir(funcao, pedidos, vips)
        print(f"  {nome + ':':19s}{mediana:6.1f} ms ({menor:.1f}-{maior:.1f})"
              .replace(".", ","))

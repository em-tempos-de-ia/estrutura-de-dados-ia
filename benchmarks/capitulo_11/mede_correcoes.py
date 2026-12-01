"""Versões incrementais do código da seção 11.6 (Tabela 11.6).

V0: código da IA; V1: V0 com set para os VIPs; V2: V1 com join;
V3: V2 com deque (igual ao código do auditor). Usa o gerador e a função medir
de audit_laboratory.py: cada rodada recebe uma cópia intacta dos pedidos.
Mede com 20.000 e 200.000 pedidos (5.000 VIPs, 10 itens por pedido).
"""
import copy
import sys
from collections import deque
from audit_laboratory import (gerar_dados_estresse, medir,
                              processar_pedidos_ia, processar_pedidos_auditor)

def v1_set(pedidos, clientes_vip):
    vips_set = set(clientes_vip)
    resultados = []
    for pedido in pedidos:
        if pedido['cliente_id'] in vips_set:
            pedido['desconto'] = 0.15
        resumo = ""
        for item in pedido['itens']:
            resumo += item + "; "
        pedido['resumo'] = resumo
        resultados.insert(0, pedido)
    return resultados

def v2_set_join(pedidos, clientes_vip):
    vips_set = set(clientes_vip)
    resultados = []
    for pedido in pedidos:
        if pedido['cliente_id'] in vips_set:
            pedido['desconto'] = 0.15
        itens = pedido['itens']
        pedido['resumo'] = "; ".join(itens) + "; " if itens else ""
        resultados.insert(0, pedido)
    return resultados

VERSOES = (("V0", processar_pedidos_ia), ("V1", v1_set), ("V2", v2_set_join),
           ("V3", processar_pedidos_auditor))

if __name__ == "__main__":
    for n, aquecimento, rodadas in ((20000, 3, 10), (200000, 1, 3)):
        pedidos, vips = gerar_dados_estresse(n, 5000)
        ref = processar_pedidos_ia(copy.deepcopy(pedidos), vips)
        for nome, f in VERSOES:
            assert f(copy.deepcopy(pedidos), vips) == ref, nome
        print(f"n = {n} ({rodadas} rodadas após {aquecimento} de aquecimento)")
        for nome, f in VERSOES:
            mediana, menor, maior = medir(f, pedidos, vips, aquecimento, rodadas)
            print(f"  {nome}: {mediana:9.1f} ms ({menor:.1f}-{maior:.1f})")
        sys.stdout.flush()

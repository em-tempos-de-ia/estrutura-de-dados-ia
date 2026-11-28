import os
for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS"):
    os.environ[var] = "1"  # bibliotecas numéricas limitadas a 1 thread

import platform
import time
from importlib.metadata import version

import numpy as np
import hnswlib

N_VETORES = 100_000
DIMENSOES = 128
N_CONSULTAS = 200  # média de várias consultas
K = 5


def br(x, casas):
    """Formata no padrão brasileiro: 1.234,56."""
    return f"{x:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def gera_base(rng, dim_intrinseca=None):
    """Base e consultas normalizadas. Sem dim_intrinseca, os vetores ocupam
    todas as direções por igual; com ela, ficam perto de um subespaço dessa
    dimensão (projeção mais um pequeno ruído)."""
    n = N_VETORES + N_CONSULTAS
    if dim_intrinseca is None:
        v = rng.standard_normal((n, DIMENSOES), dtype=np.float32)
    else:
        projecao = rng.standard_normal((dim_intrinseca, DIMENSOES), dtype=np.float32)
        latentes = rng.standard_normal((n, dim_intrinseca), dtype=np.float32)
        ruido = rng.standard_normal((n, DIMENSOES), dtype=np.float32)
        v = latentes @ projecao + 0.1 * ruido
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v[:N_VETORES], v[N_VETORES:]


def forca_bruta(base, consultas):
    """Resposta exata, O(n × d) por consulta."""
    vizinhos = []
    inicio = time.perf_counter()
    for q in consultas:
        sim = base @ q                        # normalizados: produto escalar = cosseno
        top = np.argpartition(sim, -K)[-K:]   # O(n), sem ordenar a base inteira
        vizinhos.append(top[np.argsort(-sim[top])])
    return vizinhos, (time.perf_counter() - inicio) / len(consultas)


def hnsw(base, consultas, exatos, t_exata):
    indice = hnswlib.Index(space="cosine", dim=DIMENSOES)
    indice.init_index(max_elements=len(base), ef_construction=200, M=16,
                      random_seed=100)
    indice.set_num_threads(1)
    inicio = time.perf_counter()
    indice.add_items(base, np.arange(len(base)))
    construcao = round(time.perf_counter() - inicio, 1)  # s, como impresso
    print(f"  HNSW: índice construído em {br(construcao, 1)} s")
    for ef in (50, 200):
        indice.set_ef(ef)
        rotulos = []
        inicio = time.perf_counter()
        for q in consultas:                   # uma chamada por consulta, como acima
            r, _ = indice.knn_query(q, k=K)
            rotulos.append(r[0])
        t = round((time.perf_counter() - inicio) / len(consultas) * 1e6)  # µs
        acertos = sum(len(set(r) & set(e)) for r, e in zip(rotulos, exatos))
        recall = acertos / (K * len(consultas))  # fração dos vizinhos exatos achados
        print(f"  HNSW, ef = {ef}: {br(t, 0)} µs por consulta, "
              f"recall@{K} = {br(recall, 3)}, {br(t_exata / t, 1)}x mais rápido")
        if t < t_exata:  # consultas para a economia pagar a construção
            n_eq = construcao * 1e6 / (t_exata - t)
            print(f"    construção compensada após {br(n_eq, 0)} consultas")


print(f"{br(N_VETORES, 0)} vetores de {DIMENSOES} dimensões, "
      f"{N_CONSULTAS} consultas, k = {K}")
print(f"Python {platform.python_version()}, NumPy {np.__version__}, "
      f"hnswlib {version('hnswlib')}, 1 thread")

rng = np.random.default_rng(42)
for nome, dim_intrinseca in (("aleatória", None),
                              ("perto de um subespaço de dimensão 16", 16)):
    base, consultas = gera_base(rng, dim_intrinseca)
    exatos, t_exata = forca_bruta(base, consultas)
    t_exata = round(t_exata * 1e6)           # µs; o ganho usa os valores impressos
    print(f"\nBase {nome}")
    print(f"  Força bruta: {br(t_exata, 0)} µs por consulta")
    hnsw(base, consultas, exatos, t_exata)

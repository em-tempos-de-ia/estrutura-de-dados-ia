import random
from memory_profiler import profile

@profile
def carregar_relatorio(caminho):
    with open(caminho) as arquivo:
        linhas = arquivo.readlines()
    dados = [l.strip().split(',') for l in linhas]
    return dados

def gerar_relatorio(caminho, n_linhas=1_000_000, semente=42):
    rng = random.Random(semente)
    with open(caminho, "w") as f:
        for i in range(n_linhas):
            f.write(f"{i},CLI-{rng.randint(0, 99999)},{rng.uniform(1, 5000):.2f},"
                    f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d},PAGO\n")

if __name__ == "__main__":
    gerar_relatorio("relatorio.csv")
    carregar_relatorio("relatorio.csv")

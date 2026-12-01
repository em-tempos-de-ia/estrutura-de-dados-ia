import math

# Preços da AWS Lambda, x86, us-east-1, consultados em 1 dez. 2026
# (sem o nível gratuito)
PRECO_POR_REQUISICAO = 0.20 / 1_000_000   # US$ 0,20 por milhão de requisições
PRECO_POR_GB_SEGUNDO = 0.0000166667        # US$ por GB-segundo
LIMITE_LAMBDA_S = 900                      # tempo máximo de uma execução

# Modelo de tempo: coeficientes hipotéticos, não medições
TEMPO_FIXO_MS = 0.5       # custo fixo de cada requisição
NS_POR_OPERACAO = 10      # custo de cada operação elementar

OPERACOES = {
    "O(1)": lambda n: 1,
    "O(log n)": lambda n: math.log2(n),
    "O(n)": lambda n: n,
    "O(n log n)": lambda n: n * math.log2(n),
    "O(n²)": lambda n: n ** 2,
}


def tempo_ms(complexidade, n_entrada):
    """Tempo estimado de UMA execução que processa n_entrada elementos."""
    operacoes = OPERACOES[complexidade](n_entrada)
    return TEMPO_FIXO_MS + operacoes * NS_POR_OPERACAO / 1_000_000


def custo_mensal(tempo_por_execucao_ms, n_requisicoes, memoria_mb=1769):
    """Taxa por requisição + GB-segundos, como na AWS Lambda. O tempo pode
    vir do modelo acima ou de um benchmark; a duração cobrada é arredondada
    para cima, ao milissegundo."""
    cobrado_s = math.ceil(tempo_por_execucao_ms) / 1000
    gb_segundos = n_requisicoes * cobrado_s * memoria_mb / 1024
    return (n_requisicoes * PRECO_POR_REQUISICAO
            + gb_segundos * PRECO_POR_GB_SEGUNDO)


def br(x, casas):
    return f"{x:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


if __name__ == "__main__":
    N, REQ = 10_000, 1_000_000
    print("SIMULAÇÃO DE CUSTO NA AWS LAMBDA (x86, us-east-1, 1.769 MB)")
    print(f"{br(REQ, 0)} requisições/mês; entrada de cada requisição: "
          f"N = {br(N, 0)} e 2N = {br(2 * N, 0)}\n")
    print(f"{'Complexidade':<12}| {'Tempo (N)':>11} | {'Tempo (2N)':>11} | "
          f"{'Custo/mês (N)':>14} | {'Custo/mês (2N)':>14} | Fator")
    for c in OPERACOES:
        t1, t2 = tempo_ms(c, N), tempo_ms(c, 2 * N)
        c1, c2 = custo_mensal(t1, REQ), custo_mensal(t2, REQ)
        aviso = "  <- passa de 15 min" if t2 / 1000 > LIMITE_LAMBDA_S else ""
        print(f"{c:<12}| {br(t1, 2):>8} ms | {br(t2, 2):>8} ms | "
              f"US$ {br(c1, 2):>10} | US$ {br(c2, 2):>10} | "
              f"{br(c2 / c1, 2)}x{aviso}")
    base = custo_mensal(tempo_ms("O(n²)", N), REQ)
    dobro = custo_mensal(tempo_ms("O(n²)", N), 2 * REQ)
    print(f"\nO(n²), N = {br(N, 0)}, o dobro de requisições: "
          f"US$ {br(dobro, 2)} ({br(dobro / base, 2)}x)")

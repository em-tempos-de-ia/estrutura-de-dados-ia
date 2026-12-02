import json
import sys
from pathlib import Path
from ast_inspector import analisar_codigo_fonte
from agent_prompts import PROMPT_SISTEMA_AUDITOR

NAO_AVALIADA = {"tempo": "não avaliada (mock)",
                "espaco_auxiliar": "não avaliada (mock)"}

# ATENÇÃO: esta função é um MOCK (simulação) para fins didáticos.
# Ela NÃO chama nenhum provedor de IA de verdade: aprova o arquivo
# quando a AST não encontra alertas e reprova quando encontra, sem
# análise semântica. Em produção, substitua o corpo desta função pela
# chamada ao SDK do provedor de LLM de sua escolha, enviando
# PROMPT_SISTEMA_AUDITOR e prompt_usuario, mantendo a mesma assinatura
# e validando o JSON recebido (campos e tipos) antes de usá-lo.
def chamar_llm_auditora(codigo: str, alertas_ast: list) -> dict:
    prompt_usuario = f"""
    CÓDIGO PARA AUDITORIA:
    ```python
    {codigo}
    ```

    ALERTAS DETECTADOS VIA AST:
    {json.dumps(alertas_ast, indent=2)}
    """

    print("[Agente Auditor] Simulando a resposta do LLM (mock)...")

    # Resposta simulada (mock): troque por uma chamada real de API aqui
    resposta_mock = {
        "aprovado": len(alertas_ast) == 0,
        "complexidade_original": NAO_AVALIADA,
        "complexidade_refatorada": NAO_AVALIADA,
        "hipoteses": "Nenhuma: o mock não analisa o código.",
        "diagnostico": "; ".join(a["mensagem"] for a in alertas_ast)
                       or "Nenhum alerta da AST.",
        "trade_off": "",
        "codigo_refatorado": ""
    }
    return resposta_mock

def auditar_arquivo(caminho_arquivo: str):
    print(f"=== AUDITANDO: {caminho_arquivo} ===")
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as f:
            codigo = f.read()
        # 1. Análise estática
        alertas = analisar_codigo_fonte(codigo)
    except (OSError, UnicodeDecodeError, SyntaxError) as erro:
        print(f"ERRO: não foi possível auditar o arquivo ({erro})")
        return None
    print(f"Alertas AST encontrados: {len(alertas)}")
    for a in alertas:
        print(f"  - Linha {a['linha']} [{a['tipo']}]: {a['mensagem']}")

    # 2. Análise semântica (mock, ver aviso acima)
    resultado = chamar_llm_auditora(codigo, alertas)
    return resultado

def falha(mensagem: str):
    # Código 2: a auditoria não pôde ser feita (diferente de reprovar)
    print(mensagem, file=sys.stderr)
    sys.exit(2)

def listar_arquivos(caminho: str) -> list:
    # Aceita um arquivo .py ou uma pasta (percorrida com as subpastas)
    p = Path(caminho)
    if p.is_dir():
        arquivos = sorted(p.rglob("*.py"))
        if not arquivos:
            falha(f"Nenhum arquivo .py em {caminho}: nada foi auditado.")
        return arquivos
    if p.is_file():
        return [p]
    falha(f"Caminho não encontrado: {caminho}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        falha("Uso: python audit_agent.py <arquivo.py ou pasta>")
    reprovados = erros = 0
    for arquivo in listar_arquivos(sys.argv[1]):
        resultado = auditar_arquivo(str(arquivo))
        if resultado is None:
            erros += 1
            continue
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
        if resultado["aprovado"] is not True:   # false ou null reprovam
            reprovados += 1
    print(f"Arquivos reprovados: {reprovados}; com erro: {erros}")
    # Saída 0: todos aprovados; 1: algum reprovado; 2: a auditoria falhou.
    # Qualquer código diferente de 0 faz o job falhar no GitHub Actions.
    sys.exit(2 if erros else 1 if reprovados else 0)

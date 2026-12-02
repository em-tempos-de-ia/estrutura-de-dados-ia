import ast

class AnalisadorAST(ast.NodeVisitor):
    def __init__(self):
        self.alertas = []
        self.profundidade_loop_atual = 0

    def visit_For(self, node):
        self.profundidade_loop_atual += 1
        if self.profundidade_loop_atual > 1:
            self.alertas.append({
                "tipo": "LACO_ANINHADO",
                "linha": node.lineno,
                "mensagem": f"Laço 'for' aninhado (profundidade "
                            f"{self.profundidade_loop_atual}). Risco de O(n²) "
                            f"se os laços crescerem com a entrada."
            })
        self.generic_visit(node)
        self.profundidade_loop_atual -= 1

    def visit_While(self, node):
        self.profundidade_loop_atual += 1
        if self.profundidade_loop_atual > 1:
            self.alertas.append({
                "tipo": "LACO_ANINHADO",
                "linha": node.lineno,
                "mensagem": "Laço 'while' aninhado. Risco de O(n²) "
                            "se os laços crescerem com a entrada."
            })
        self.generic_visit(node)
        self.profundidade_loop_atual -= 1

    def visit_Call(self, node):
        # Detecta lista.pop(0) ou lista.insert(0, v) dentro de laços
        primeiro_arg_zero = (node.args
                             and isinstance(node.args[0], ast.Constant)
                             and node.args[0].value == 0)
        if (isinstance(node.func, ast.Attribute) and primeiro_arg_zero
                and self.profundidade_loop_atual > 0):
            nome_metodo = node.func.attr
            if nome_metodo == "pop":
                self.alertas.append({
                    "tipo": "DESLOCAMENTO_MEMORIA_POP0",
                    "linha": node.lineno,
                    "mensagem": "pop(0) dentro de laço: possível deslocamento "
                                "O(n) por operação, se o objeto for uma list. "
                                "Para filas, considere collections.deque."
                })
            elif nome_metodo == "insert":
                self.alertas.append({
                    "tipo": "DESLOCAMENTO_MEMORIA_INSERT0",
                    "linha": node.lineno,
                    "mensagem": "insert(0, ...) dentro de laço: possível "
                                "deslocamento O(n) por operação, se o objeto "
                                "for uma list. Para filas, considere "
                                "collections.deque."
                })
        self.generic_visit(node)

def analisar_codigo_fonte(codigo: str):
    tree = ast.parse(codigo)
    analisador = AnalisadorAST()
    analisador.visit(tree)
    return analisador.alertas

def remover_contatos_duplicados(contatos):
    unicos = []
    for contato in contatos:
        if contato not in unicos:
            unicos.append(contato)
    return unicos

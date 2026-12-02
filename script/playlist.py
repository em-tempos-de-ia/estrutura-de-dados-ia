# Solução sugerida por IA (não auditada)
def encontrar_musicas_duplicadas_ingenua(playlist):
    duplicadas = []
    for i in range(len(playlist)):
        for j in range(i + 1, len(playlist)):
            if playlist[i] == playlist[j]:
                if playlist[i] not in duplicadas:
                    duplicadas.append(playlist[i])
    return duplicadas

# Solução auditada e otimizada
def encontrar_musicas_duplicadas_otimizada(playlist):
    vistas = set()
    duplicadas = set()

    for musica in playlist:
        if musica in vistas:
            duplicadas.add(musica)
        else:
            vistas.add(musica)

    return list(duplicadas)

def normalizar(texto):
    return texto.strip().lower()

def filtro_ingenuo(registro, bloqueados):
    # normaliza de novo a lista inteira de bloqueados a cada registro
    return normalizar(registro) not in [normalizar(b) for b in bloqueados]

def main():
    bloqueados = [f" Termo-{i} " for i in range(20)]
    registros = [f"termo-{i}" for i in range(20_000)]
    return [r for r in registros if filtro_ingenuo(r, bloqueados)]

if __name__ == "__main__":
    main()

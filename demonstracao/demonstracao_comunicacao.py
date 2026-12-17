
"""Parte 2: Demonstração da comunicação entre três nós."""

from src.sincronizacao import NoRede


def exibir_estado(nos):
    print("\nEstado atual da rede:")

    for no in nos:
        cadeia = no.blockchain.chain

        print(
            f"{no.node_id} | "
            f"Endereco: {no.endereco} | "
            f"Blocos: {len(cadeia)} | "
            f"Ultimo hash: {cadeia[-1].hash}"
        )


def main():
    nos = [
        NoRede("No-1", difficulty=2),
        NoRede("No-2", difficulty=2),
        NoRede("No-3", difficulty=2)
    ]

    try:
        print("=== INICIANDO REDE DISTRIBUIDA ===")

        # Inicializa os tres servidores HTTP
        for no in nos:
            no.conectar()
            print(f"{no.node_id}: {no.endereco}")

        # Registra os demais nos como peers
        for origem in nos:
            for destino in nos:
                if origem != destino:
                    origem.registrar_peer(destino.endereco)

        exibir_estado(nos)

        # Cada no cria e propaga um bloco
        for no in nos:
            print(f"\n=== CRIACAO DE BLOCO EM {no.node_id} ===")

            bloco = no.minerar_e_adicionar(
                f"Transacao criada pelo {no.node_id}"
            )

            print(f"Indice: {bloco.index}")
            print(f"Hash: {bloco.hash}")
            print(f"Nonce: {bloco.nonce}")

            alcancados = no.propagar_bloco(bloco)

            print(
                f"Propagacao: {len(alcancados)}"
                f"/{len(no.peers)} peers aceitaram o bloco."
            )

            for peer in sorted(no.peers):
                if peer in alcancados:
                    print(f"[OK] {peer}")
                else:
                    print(f"[FALHA] {peer}")

            if len(alcancados) != len(no.peers):
                raise RuntimeError("Falha na propagacao.")

            exibir_estado(nos)

        # Compara todos os campos das tres cadeias
        cadeias = [
            [bloco.to_dict() for bloco in no.blockchain.chain]
            for no in nos
        ]

        iguais = all(
            cadeia == cadeias[0]
            for cadeia in cadeias
        )

        validas = all(
            no.blockchain.is_valid()
            for no in nos
        )

        print("\n=== RESULTADO FINAL ===")
        print(f"Total de nos: {len(nos)}")
        print(f"Blocos por no: {len(cadeias[0])}")
        print(f"Cadeias identicas: {iguais}")
        print(f"Cadeias validas: {validas}")

        if not iguais or not validas or len(cadeias[0]) != 4:
            raise RuntimeError("Falha na verificacao final.")

        print("Comunicacao demonstrada com sucesso!")

    finally:
        for no in nos:
            no.desconectar()

        print("\nTodos os nos foram desconectados.")


if __name__ == "__main__":
    main()

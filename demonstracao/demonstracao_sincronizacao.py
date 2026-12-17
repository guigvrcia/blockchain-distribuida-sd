"""Demonstração (Parte 5): desconexão, avanço da rede, reconexão e sincronização."""

from src.sincronizacao import NoRede


def mostrar_estado(titulo, nos):
    print(f'\n=== {titulo} ===')
    for no in nos:
        status = 'CONECTADO' if no.conectado else 'DESCONECTADO'
        ultimo = no.blockchain.chain[-1]
        print(
            f'  {no.node_id} [{status}] -> blocos={len(no.blockchain.chain)}, '
            f'ultimo=#{ultimo.index} ({ultimo.hash[:10]}...)'
        )


def main():
    nos = [
        NoRede('No-1', difficulty=2),
        NoRede('No-2', difficulty=2),
        NoRede('No-3', difficulty=2),
    ]

    try:
        for no in nos:
            no.conectar()
        for a in nos:
            for b in nos:
                a.registrar_peer(b.endereco)

        # 1. Bloco inicial propagado para todos os nós
        b1 = nos[0].minerar_e_adicionar('Alice paga Bob 10')
        nos[0].propagar_bloco(b1)
        mostrar_estado('1. Rede sincronizada com bloco #1', nos)

        # 2. Desconexão do Nó 3
        nos[2].desconectar()
        mostrar_estado('2. No-3 desconectado da rede', nos)

        # 3. Rede continua produzindo blocos enquanto No-3 está offline
        b2 = nos[0].minerar_e_adicionar('Bob paga Carol 5')
        nos[0].propagar_bloco(b2)
        b3 = nos[1].minerar_e_adicionar('Carol paga Davi 2')
        nos[1].propagar_bloco(b3)
        mostrar_estado('3. No-1 e No-2 mineraram #2 e #3; No-3 ficou atrasado', nos)

        # 4. Reconexão e sincronização automática do No-3
        atualizado = nos[2].reconectar()
        print(f'\nReconexão do No-3 -> cadeia atualizada? {atualizado}')
        mostrar_estado('4. Após reconexão e sincronização do No-3', nos)

        hashes = {tuple(b.hash for b in no.blockchain.chain) for no in nos}
        print(f'\nConsenso atingido entre os 3 nós? {len(hashes) == 1}')
    finally:
        for no in nos:
            no.desconectar()


if __name__ == '__main__':
    main()

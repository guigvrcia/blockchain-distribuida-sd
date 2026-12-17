"""Demonstração: Proof of Work, trabalho acumulado e consenso."""

import time

from src.blockchain import Blockchain
from src.consenso import (calcular_trabalho_acumulado, minerar_bloco,
                          selecionar_melhor_cadeia)


def demonstrar_mineracao():
    print('=== 1. Demonstração do Proof of Work (PoW) ===')
    for difficulty in (1, 2, 3):
        bc = Blockchain(difficulty=difficulty)
        bloco = bc.create_block(f'Transação com dificuldade {difficulty}')
        inicio = time.perf_counter()
        minerar_bloco(bloco, difficulty)
        duracao_ms = (time.perf_counter() - inicio) * 1000
        bc.append_block(bloco)

        print(
            f'  Dificuldade {difficulty} -> nonce={bloco.nonce:<6} '
            f'hash={bloco.hash[:16]}... ({duracao_ms:.2f} ms)'
        )


def demonstrar_consenso():
    print('\n=== 2. Trabalho acumulado e seleção da melhor cadeia ===')
    difficulty = 2

    # Base comum (Gênesis + Bloco #1)
    base = Blockchain(difficulty=difficulty)
    base.append_block(minerar_bloco(base.create_block('Bloco comum #1'), difficulty))

    # Fork A: 1 bloco adicional (3 blocos no total)
    fork_a = Blockchain(difficulty=difficulty)
    fork_a.chain = list(base.chain)
    fork_a.append_block(minerar_bloco(fork_a.create_block('Fork A #2'), difficulty))

    # Fork B: 2 blocos adicionais (4 blocos no total, válido)
    fork_b = Blockchain(difficulty=difficulty)
    fork_b.chain = list(base.chain)
    fork_b.append_block(minerar_bloco(fork_b.create_block('Fork B #2'), difficulty))
    fork_b.append_block(minerar_bloco(fork_b.create_block('Fork B #3'), difficulty))

    # Fork C: 3 blocos adicionais, porém adulterado (5 blocos no total, inválido)
    fork_c = Blockchain(difficulty=difficulty)
    fork_c.chain = list(base.chain)
    for txt in ('Fork C #2', 'Fork C #3', 'Fork C #4'):
        fork_c.append_block(minerar_bloco(fork_c.create_block(txt), difficulty))
    fork_c.chain[2].data = 'Fork C #2 ADULTERADO'

    for nome, bc in (('Fork A (atual)', fork_a), ('Fork B', fork_b), ('Fork C', fork_c)):
        trabalho = calcular_trabalho_acumulado(bc.chain, difficulty)
        print(
            f'  {nome:16} -> blocos={len(bc.chain)}, '
            f'trabalho={trabalho:<4}, valida={bc.is_valid()}'
        )

    escolhida, atualizada = selecionar_melhor_cadeia(
        fork_a.chain,
        [fork_b.chain, fork_c.chain],
        difficulty=difficulty,
    )

    print(f'\nCadeia atual foi substituída? {atualizada}')
    print(
        f'Cadeia vencedora: {len(escolhida)} blocos, '
        f'trabalho={calcular_trabalho_acumulado(escolhida, difficulty)}, '
        f'último dado={escolhida[-1].data!r}'
    )


if __name__ == '__main__':
    demonstrar_mineracao()
    demonstrar_consenso()
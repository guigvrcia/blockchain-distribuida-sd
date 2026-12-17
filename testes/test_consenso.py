import unittest

from src.blockchain import Blockchain
from src.consenso import (calcular_trabalho_acumulado, minerar_bloco,
                          selecionar_melhor_cadeia, verificar_proof_of_work)


def construir_cadeia_minerada(dados, difficulty=2, bc_base=None):
    if bc_base is None:
        bc = Blockchain(difficulty=difficulty)
    else:
        bc = Blockchain(difficulty=difficulty)
        bc.chain = list(bc_base.chain)

    for item in dados:
        bloco = minerar_bloco(bc.create_block(item), difficulty)
        bc.append_block(bloco)

    return bc


class TestConsenso(unittest.TestCase):

    def test_minerar_bloco_atende_proof_of_work(self):
        for difficulty in (0, 1, 2, 3):
            with self.subTest(difficulty=difficulty):
                bc = Blockchain(difficulty=difficulty)
                bloco = minerar_bloco(bc.create_block('Tx teste'), difficulty)

                self.assertTrue(bloco.hash.startswith('0' * difficulty))
                self.assertEqual(bloco.hash, bloco.calculate_hash())
                self.assertTrue(verificar_proof_of_work(bloco, difficulty))
                bc.append_block(bloco)
                self.assertEqual(len(bc.chain), 2)

    def test_verificar_proof_of_work_rejeita_bloco_invalido(self):
        bc = Blockchain(difficulty=2)
        bloco = bc.create_block('Sem mineracao')

        while bloco.hash.startswith('00'):
            bloco.nonce += 1
            bloco.hash = bloco.calculate_hash()

        self.assertFalse(verificar_proof_of_work(bloco, difficulty=2))

        minerar_bloco(bloco, difficulty=2)
        self.assertTrue(verificar_proof_of_work(bloco, difficulty=2))

        bloco.data = 'Adulterado'
        self.assertFalse(verificar_proof_of_work(bloco, difficulty=2))

    def test_dificuldade_invalida_gera_erro(self):
        bloco = Blockchain().create_block('Teste')
        for invalida in (-1, True, '2', 1.5):
            with self.subTest(dificuldade=invalida):
                with self.assertRaises(ValueError):
                    minerar_bloco(bloco, invalida)
                with self.assertRaises(ValueError):
                    verificar_proof_of_work(bloco, invalida)
                with self.assertRaises(ValueError):
                    calcular_trabalho_acumulado([], invalida)
                with self.assertRaises(ValueError):
                    selecionar_melhor_cadeia([], [], invalida)

    def test_calcular_trabalho_acumulado(self):
        self.assertEqual(calcular_trabalho_acumulado([], difficulty=2), 0)

        bc_apenas_genesis = Blockchain(difficulty=2)
        self.assertEqual(
            calcular_trabalho_acumulado(bc_apenas_genesis.chain, difficulty=2),
            0,
        )

        bc_dif_0 = construir_cadeia_minerada(['A', 'B', 'C'], difficulty=0)
        self.assertEqual(
            calcular_trabalho_acumulado(bc_dif_0.chain, difficulty=0), 3
        )

        bc_dif_2 = construir_cadeia_minerada(['A', 'B', 'C'], difficulty=2)
        self.assertEqual(
            calcular_trabalho_acumulado(bc_dif_2.chain, difficulty=2),
            3 * (16 ** 2),
        )

    def test_selecionar_melhor_cadeia_maior_trabalho(self):
        base = construir_cadeia_minerada(['Bloco 1'], difficulty=2)
        fork_menor = construir_cadeia_minerada(['2A'], difficulty=2, bc_base=base)
        fork_medio = construir_cadeia_minerada(['2B', '3B'], difficulty=2, bc_base=base)
        fork_maior = construir_cadeia_minerada(
            ['2C', '3C', '4C'], difficulty=2, bc_base=base
        )

        escolhida, atualizada = selecionar_melhor_cadeia(
            fork_menor.chain,
            [fork_medio.chain, fork_maior.chain],
            difficulty=2,
        )

        self.assertTrue(atualizada)
        self.assertEqual(
            [b.hash for b in escolhida],
            [b.hash for b in fork_maior.chain],
        )

    def test_selecionar_melhor_cadeia_empate_mantem_atual(self):
        base = construir_cadeia_minerada(['Bloco 1'], difficulty=2)
        fork_a = construir_cadeia_minerada(['2A'], difficulty=2, bc_base=base)
        fork_b = construir_cadeia_minerada(['2B'], difficulty=2, bc_base=base)

        escolhida, atualizada = selecionar_melhor_cadeia(
            fork_a.chain,
            [fork_b.chain],
            difficulty=2,
        )

        self.assertFalse(atualizada)
        self.assertEqual(
            [b.hash for b in escolhida],
            [b.hash for b in fork_a.chain],
        )

    def test_selecionar_melhor_cadeia_rejeita_cadeia_adulterada_maior(self):
        base = construir_cadeia_minerada(['Bloco 1'], difficulty=2)
        fork_valido = construir_cadeia_minerada(['2A'], difficulty=2, bc_base=base)
        fork_adulterado = construir_cadeia_minerada(
            ['2B', '3B', '4B'], difficulty=2, bc_base=base
        )
        fork_adulterado.chain[2].data = 'Dado falsificado'

        escolhida, atualizada = selecionar_melhor_cadeia(
            fork_valido.chain,
            [fork_adulterado.chain],
            difficulty=2,
        )

        self.assertFalse(atualizada)
        self.assertEqual(
            [b.hash for b in escolhida],
            [b.hash for b in fork_valido.chain],
        )


if __name__ == '__main__':
    unittest.main()
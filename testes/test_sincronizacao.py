import unittest

from src.sincronizacao import NoRede


class TestSincronizacao(unittest.TestCase):
    def setUp(self):
        self.nos = [
            NoRede('No-1', difficulty=2),
            NoRede('No-2', difficulty=2),
            NoRede('No-3', difficulty=2),
        ]
        for no in self.nos:
            no.conectar()
        for a in self.nos:
            for b in self.nos:
                a.registrar_peer(b.endereco)

    def tearDown(self):
        for no in self.nos:
            no.desconectar()

    def test_desconectar_reconectar_e_sincronizar(self):
        b1 = self.nos[0].minerar_e_adicionar('Tx 1')
        self.nos[0].propagar_bloco(b1)

        # Desconecta No-3 antes de novos blocos
        self.nos[2].desconectar()
        self.assertFalse(self.nos[2].conectado)

        b2 = self.nos[0].minerar_e_adicionar('Tx 2')
        self.nos[0].propagar_bloco(b2)
        b3 = self.nos[1].minerar_e_adicionar('Tx 3')
        self.nos[1].propagar_bloco(b3)

        self.assertEqual(len(self.nos[0].blockchain.chain), 4)
        self.assertEqual(len(self.nos[1].blockchain.chain), 4)
        self.assertEqual(len(self.nos[2].blockchain.chain), 2)

        # Reconecta No-3 e verifica atualização da cadeia
        atualizado = self.nos[2].reconectar()
        self.assertTrue(atualizado)
        self.assertTrue(self.nos[2].conectado)
        self.assertEqual(len(self.nos[2].blockchain.chain), 4)
        self.assertEqual(
            [b.to_dict() for b in self.nos[2].blockchain.chain],
            [b.to_dict() for b in self.nos[0].blockchain.chain],
        )

    def test_rejeita_cadeia_adulterada_mesmo_maior(self):
        # No-1 e No-2 têm cadeia válida menor; No-3 terá cadeia maior porém adulterada
        self.nos[2].desconectar()
        b1 = self.nos[0].minerar_e_adicionar('Valido 1')
        self.nos[0].propagar_bloco(b1)

        # No-3 minera 3 blocos localmente e adultera um deles
        self.nos[2].minerar_e_adicionar('A')
        self.nos[2].minerar_e_adicionar('B')
        self.nos[2].minerar_e_adicionar('C')
        self.nos[2].blockchain.chain[1].data = 'Adulterado'
        self.nos[2].conectar()

        # No-1 sincroniza, mas deve rejeitar a cadeia inválida do No-3
        atualizado = self.nos[0].sincronizar()
        self.assertFalse(atualizado)
        self.assertEqual(len(self.nos[0].blockchain.chain), 2)

    def test_nao_sincroniza_se_desconectado(self):
        self.nos[2].desconectar()
        with self.assertRaises(RuntimeError):
            self.nos[2].sincronizar()

    def test_seleciona_cadeia_com_maior_trabalho(self):
        # Isola No-3 com cadeia menor e No-1/No-2 com cadeia maior
        self.nos[2].desconectar()
        b1 = self.nos[0].minerar_e_adicionar('Bloco 1')
        self.nos[0].propagar_bloco(b1)
        b2 = self.nos[1].minerar_e_adicionar('Bloco 2')
        self.nos[1].propagar_bloco(b2)

        # No-3 cria apenas 1 bloco alternativo
        self.nos[2].minerar_e_adicionar('Fork menor')
        self.assertEqual(len(self.nos[2].blockchain.chain), 2)

        # Ao reconectar, No-3 adota a cadeia válida de maior trabalho (3 blocos)
        self.assertTrue(self.nos[2].reconectar())
        self.assertEqual(len(self.nos[2].blockchain.chain), 3)
        self.assertEqual(
            [b.hash for b in self.nos[2].blockchain.chain],
            [b.hash for b in self.nos[0].blockchain.chain],
        )


if __name__ == '__main__':
    unittest.main()

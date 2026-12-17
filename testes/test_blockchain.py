import unittest
from src.blockchain import Block, Blockchain


class TestBlockchain(unittest.TestCase):

    # Testa a criação do bloco gênesis
    def test_genesis(self):
        a, b = Blockchain(), Blockchain()

        self.assertEqual(
            a.chain[0].to_dict(),
            b.chain[0].to_dict()
        )

        self.assertEqual(
            a.chain[0].previous_hash, '0' * 64
        )

    # Testa a geração do hash SHA-256
    def test_hash(self):
        block = Blockchain().create_block('Teste')

        self.assertEqual(len(block.hash), 64)

        self.assertEqual(
            block.hash, block.calculate_hash()
        )

        block.data = 'Alterado'

        self.assertNotEqual(
            block.hash, block.calculate_hash()
        )

    # Testa o encadeamento dos blocos
    def test_encadeamento(self):
        bc = Blockchain()

        first = bc.create_block('Primeiro')
        self.assertEqual(len(bc.chain), 1)

        bc.append_block(first)

        second = bc.create_block('Segundo')
        bc.append_block(second)

        self.assertEqual(len(bc.chain), 3)
        self.assertEqual(second.index, 2)

        self.assertEqual(
            second.previous_hash, first.hash
        )

    # Testa a conversão e reconstrução dos blocos
    def test_serializacao(self):
        block = Blockchain().create_block('Teste')

        data = block.to_dict()
        data['data'] = 'Alterado'

        received = Block.from_dict(data)

        self.assertEqual(received.hash, block.hash)

        self.assertNotEqual(
            received.hash, received.calculate_hash()
        )

    # Testa um encadeamento incorreto
    def test_sequencia_incorreta(self):
        bc = Blockchain()

        block = bc.create_block('Teste')
        block.previous_hash = 'incorreto'

        with self.assertRaises(ValueError):
            bc.append_block(block)

        self.assertEqual(len(bc.chain), 1)


if __name__ == '__main__':
    unittest.main()

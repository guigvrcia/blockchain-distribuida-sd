import unittest
from blockchain import Block, Blockchain


# Minerador apenas para os testes (a mineração real é da parte de consenso)
def mine(block, difficulty):
    while not block.hash.startswith('0' * difficulty):
        block.nonce += 1
        block.hash = block.calculate_hash()

    return block


def build_chain(difficulty=0):
    bc = Blockchain(difficulty)

    for data in ('Primeiro', 'Segundo', 'Terceiro'):
        bc.append_block(mine(bc.create_block(data), difficulty))

    return bc


class TestValidacao(unittest.TestCase):

    def positions(self, bc):
        return {position for position, _ in bc.find_errors()}

    def test_cadeia_valida(self):
        self.assertTrue(build_chain().is_valid())
        self.assertTrue(build_chain(difficulty=2).is_valid())

    def test_dado_adulterado(self):
        bc = build_chain()
        bc.chain[1].data = 'Alterado'

        self.assertEqual(self.positions(bc), {1})

    def test_adulterado_com_hash_recalculado(self):
        bc = build_chain()
        bc.chain[1].data = 'Alterado'
        bc.chain[1].hash = bc.chain[1].calculate_hash()

        # A falha aparece no bloco seguinte, que aponta para o hash antigo
        self.assertEqual(self.positions(bc), {2})

    def test_genesis_adulterado(self):
        bc = build_chain()
        bc.chain[0].data = 'Outro'
        bc.chain[0].hash = bc.chain[0].calculate_hash()

        self.assertIn(0, self.positions(bc))

    def test_bloco_removido_ou_reordenado(self):
        removed = build_chain()
        del removed.chain[2]
        self.assertFalse(removed.is_valid())

        swapped = build_chain()
        swapped.chain[1], swapped.chain[2] = swapped.chain[2], swapped.chain[1]
        self.assertFalse(swapped.is_valid())

    def test_cadeia_vazia(self):
        self.assertFalse(Blockchain().is_valid([]))

    def test_sem_proof_of_work(self):
        bc = Blockchain(difficulty=2)
        block = bc.create_block('Teste')

        # Garante um hash que não atende à dificuldade
        while block.hash.startswith('00'):
            block.nonce += 1
            block.hash = block.calculate_hash()

        with self.assertRaises(ValueError):
            bc.append_block(block)

        self.assertEqual(len(bc.chain), 1)

    def test_rejeita_bloco_da_rede_adulterado(self):
        bc = Blockchain()
        data = bc.create_block('Teste').to_dict()
        data['data'] = 'Alterado'

        with self.assertRaises(ValueError):
            bc.append_block(Block.from_dict(data))

    def test_tipos_invalidos(self):
        for field, value in (('index', '1'), ('nonce', True),
                             ('data', 123), ('previous_hash', None)):
            with self.subTest(field=field):
                bc = Blockchain()
                data = bc.create_block('Teste').to_dict()
                data[field] = value

                with self.assertRaises(ValueError):
                    bc.append_block(Block.from_dict(data))

    def test_campos_incorretos(self):
        data = Blockchain().create_block('Teste').to_dict()

        with self.assertRaises(ValueError):
            Block.from_dict({**data, 'extra': 1})

        del data['nonce']

        with self.assertRaises(ValueError):
            Block.from_dict(data)


if __name__ == '__main__':
    unittest.main()
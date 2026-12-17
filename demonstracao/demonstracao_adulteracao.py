"""Demonstração: adulteração de um bloco e sua detecção."""
from src.blockchain import Blockchain


def show(title, bc):
    print(f'\n--- {title} ---')

    for block in bc.chain:
        print(f'#{block.index} {block.data!r:20} hash={block.hash[:12]}... '
              f'anterior={block.previous_hash[:12]}...')

    errors = bc.find_errors()

    if not errors:
        print('Resultado: cadeia VÁLIDA')
        return

    print('Resultado: cadeia INVÁLIDA')

    for position, message in errors:
        print(f'  Bloco {position}: {message}')


bc = Blockchain()

for data in ('Alice paga Bob 10', 'Bob paga Carol 5', 'Carol paga Davi 2'):
    bc.append_block(bc.create_block(data))

show('Cadeia original', bc)

bc.chain[1].data = 'Alice paga Bob 999'
show('Dado do bloco 1 alterado', bc)

bc.chain[1].hash = bc.chain[1].calculate_hash()
show('Atacante recalcula o hash do bloco 1', bc)
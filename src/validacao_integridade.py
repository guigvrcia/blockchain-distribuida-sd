"""Validação e integridade da Blockchain.

A dificuldade é o número de zeros exigidos no início do hash (Proof of Work).
Com dificuldade 0, o Proof of Work não é verificado.
"""

HEX = set('0123456789abcdef')


def _is_hash(value):
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX


# Verifica tipos e formato dos campos (o bloco pode ter vindo da rede)
def _format_errors(block):
    errors = []

    for field in ('index', 'timestamp', 'nonce'):
        value = getattr(block, field)

        # type() em vez de isinstance(), pois True/False também seriam int
        if type(value) is not int or value < 0:
            errors.append(f"Campo '{field}' deve ser um inteiro não negativo.")

    if not isinstance(block.data, str):
        errors.append("Campo 'data' deve ser um texto.")

    for field in ('previous_hash', 'hash'):
        if not _is_hash(getattr(block, field)):
            errors.append(f"Campo '{field}' não é um hash SHA-256 válido.")

    return errors


# Verifica um bloco em relação ao bloco anterior
def validate_block(block, previous, difficulty=0):
    errors = _format_errors(block)

    if errors:
        return errors

    if block.hash != block.calculate_hash():
        errors.append('Hash não corresponde ao conteúdo (bloco adulterado).')

    if block.index != previous.index + 1:
        errors.append('Índice fora de sequência.')

    if block.previous_hash != previous.hash:
        errors.append('Encadeamento quebrado: previous_hash incorreto.')

    if not block.hash.startswith('0' * difficulty):
        errors.append('Proof of Work insuficiente.')

    return errors


# Percorre a cadeia inteira e retorna todos os problemas encontrados,
# como uma lista de tuplas (posição do bloco, mensagem)
def validate_chain(chain, genesis, difficulty=0):
    if not chain:
        return [(0, 'Cadeia vazia.')]

    errors = []

    # O gênesis é fixo: deve ser idêntico em todos os nós
    if chain[0] != genesis:
        errors.append((0, 'Bloco gênesis diferente do esperado.'))

    for position in range(1, len(chain)):
        block_errors = validate_block(
            chain[position], chain[position - 1], difficulty
        )
        errors.extend((position, message) for message in block_errors)

    return errors
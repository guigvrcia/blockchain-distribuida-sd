"""Mineração (Proof of Work) e consenso da Blockchain."""

from .blockchain import create_genesis
from .validacao_integridade import validate_chain


def _validar_dificuldade(difficulty):
    if type(difficulty) is not int or difficulty < 0:
        raise ValueError('A dificuldade deve ser um inteiro não negativo.')


#Verifica se o bloco atende ao Proof of Work para a dificuldade informada.
def verificar_proof_of_work(block, difficulty=0):

    _validar_dificuldade(difficulty)
    prefixo = '0' * difficulty
    return (
        isinstance(block.hash, str)
        and block.hash == block.calculate_hash()
        and block.hash.startswith(prefixo)
    )

#Executa o Proof of Work no bloco até encontrar um hash válido.
def minerar_bloco(block, difficulty=0):

    _validar_dificuldade(difficulty)
    prefixo = '0' * difficulty
    block.hash = block.calculate_hash()

    #Incrementa o nonce até que o hash do bloco comece com o prefixo de zeros.
    while not block.hash.startswith(prefixo):
        block.nonce += 1
        block.hash = block.calculate_hash()

    return block

#Calcula o trabalho acumulado de uma cadeia de blocos.
def calcular_trabalho_acumulado(chain, difficulty=0):

    #Cada bloco minerado além do gênese contribui com 16(hexadecimal)**difficulty
    _validar_dificuldade(difficulty)
    if not chain or len(chain) <= 1:
        return 0
    trabalho_por_bloco = 16 ** difficulty
    return (len(chain) - 1) * trabalho_por_bloco

#Seleciona a cadeia válida com maior trabalho acumulado.
def selecionar_melhor_cadeia(cadeia_atual, cadeias_candidatas, difficulty=0, genesis=None):

    _validar_dificuldade(difficulty)
    if genesis is None:
        genesis = create_genesis()

    melhor_cadeia = cadeia_atual
    cadeia_atual_valida = not validate_chain(cadeia_atual, genesis, difficulty)
    melhor_trabalho = (
        calcular_trabalho_acumulado(cadeia_atual, difficulty)
        if cadeia_atual_valida
        else -1
    )
    atualizada = False

    for candidata in cadeias_candidatas:
        if not candidata:
            continue
        if validate_chain(candidata, genesis, difficulty):
            continue

        trabalho_candidata = calcular_trabalho_acumulado(candidata, difficulty)
        if trabalho_candidata > melhor_trabalho:
            melhor_cadeia = candidata
            melhor_trabalho = trabalho_candidata
            atualizada = True

    #Retorna a melhor cadeia encontrada e se ela é diferente da atual
    return melhor_cadeia, atualizada
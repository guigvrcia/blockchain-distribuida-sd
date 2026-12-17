import hashlib
import json
import time
from dataclasses import dataclass, asdict, fields

from .validacao_integridade import validate_block, validate_chain


# Classe que representa um bloco da Blockchain
@dataclass
class Block:
    index: int
    timestamp: int
    data: str
    previous_hash: str
    nonce: int = 0
    hash: str | None = None

    # Calcula o hash na criação do bloco
    def __post_init__(self):
        if self.hash is None:
            self.hash = self.calculate_hash()

    # Gera o hash SHA-256 do bloco
    def calculate_hash(self):
        content = {
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }

        text = json.dumps(
            content,
            sort_keys=True,
            separators=(',', ':'),
            ensure_ascii=True
        )

        return hashlib.sha256(
            text.encode('utf-8')
        ).hexdigest()

    # Converte o bloco em um dicionário
    def to_dict(self):
        return asdict(self)

    # Reconstrói um bloco recebido pela rede
    @classmethod
    def from_dict(cls, data):
        expected = {field.name for field in fields(cls)}

        if not isinstance(data, dict) or set(data) != expected:
            raise ValueError('Bloco com campos ausentes ou desconhecidos.')

        if not isinstance(data['hash'], str) or not data['hash']:
            raise ValueError('Hash do bloco ausente ou inválido.')

        return cls(**data)


# Bloco gênesis, igual em todos os nós
def create_genesis():
    return Block(0, 0, 'Bloco genesis', '0' * 64)


# Classe que representa a Blockchain
class Blockchain:

    # Inicializa a cadeia com o bloco gênesis
    def __init__(self, difficulty=0):
        self.difficulty = difficulty
        self.chain = [create_genesis()]

    # Cria um novo bloco candidato
    def create_block(self, data):
        previous = self.chain[-1]

        return Block(
            previous.index + 1,
            time.time_ns(),
            data,
            previous.hash
        )

    # Adiciona um bloco à cadeia, somente se ele for válido
    def append_block(self, block):
        errors = validate_block(block, self.chain[-1], self.difficulty)

        if errors:
            raise ValueError(' '.join(errors))

        self.chain.append(block)

    # Lista as adulterações/inconsistências de uma cadeia
    # (a própria, por padrão, ou uma recebida de outro nó)
    def find_errors(self, chain=None):
        if chain is None:
            chain = self.chain

        return validate_chain(chain, create_genesis(), self.difficulty)

    # Indica se a cadeia é válida
    def is_valid(self, chain=None):
        return not self.find_errors(chain)

import hashlib
import json
import time
from dataclasses import dataclass, asdict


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
        if not isinstance(data.get('hash'), str) or not data['hash']:
            raise ValueError('Hash do bloco ausente ou inválido.')

        return cls(**data)


# Classe que representa a Blockchain
class Blockchain:

    # Inicializa a cadeia com o bloco gênesis
    def __init__(self):
        self.chain = [
            Block(0, 0, 'Bloco genesis', '0' * 64)
        ]

    # Cria um novo bloco candidato
    def create_block(self, data):
        previous = self.chain[-1]

        return Block(
            previous.index + 1,
            time.time_ns(),
            data,
            previous.hash
        )

    # Adiciona um bloco à cadeia
    def append_block(self, block):
        previous = self.chain[-1]

        if (block.index != previous.index + 1
                or block.previous_hash != previous.hash):
            raise ValueError(
                'Bloco fora da sequência da cadeia.'
            )

        self.chain.append(block)

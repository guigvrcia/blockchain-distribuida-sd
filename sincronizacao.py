"""Parte 5: Sincronização de nós independentes em rede distribuída."""

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from blockchain import Block, Blockchain


def calcular_trabalho_acumulado(chain, difficulty):
    """Calcula o trabalho acumulado de uma cadeia válida.

    Cada bloco minerado além do gênesis contribui com 16**difficulty
    (equivalente ao esforço esperado de zeros hexadecimais no Proof of Work).
    """
    if not chain:
        return 0
    trabalho_por_bloco = 16 ** difficulty if difficulty > 0 else 1
    return (len(chain) - 1) * trabalho_por_bloco


class NoRede:
    """Representa um nó independente com cópia local da Blockchain e servidor HTTP."""

    def __init__(self, node_id, host='127.0.0.1', port=0, difficulty=2):
        self.node_id = node_id
        self.host = host
        self.port = port
        self.blockchain = Blockchain(difficulty=difficulty)
        self.peers = set()
        self.conectado = False
        self._lock = threading.Lock()
        self._server = None
        self._thread = None

    @property
    def endereco(self):
        return f'http://{self.host}:{self.port}'

    def conectar(self):
        """Inicia o servidor HTTP do nó e o marca como conectado à rede."""
        if self.conectado:
            return
        no = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if not no.conectado:
                    self.send_error(503, 'No desconectado')
                    return
                if self.path == '/chain':
                    with no._lock:
                        payload = {
                            'node_id': no.node_id,
                            'difficulty': no.blockchain.difficulty,
                            'chain': [b.to_dict() for b in no.blockchain.chain],
                        }
                    body = json.dumps(payload).encode('utf-8')
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_error(404)

            def do_POST(self):
                if not no.conectado:
                    self.send_error(503, 'No desconectado')
                    return
                if self.path == '/block':
                    length = int(self.headers.get('Content-Length', 0))
                    raw = self.rfile.read(length)
                    try:
                        data = json.loads(raw.decode('utf-8'))
                        block = Block.from_dict(data)
                        with no._lock:
                            no.blockchain.append_block(block)
                        self.send_response(201)
                        self.end_headers()
                    except (ValueError, json.JSONDecodeError) as exc:
                        self.send_error(400, str(exc))
                else:
                    self.send_error(404)

            def log_message(self, format, *args):
                return  # Silencia logs padrão do HTTPServer

        self._server = ThreadingHTTPServer((self.host, self.port), Handler)
        self.port = self._server.server_port
        self.conectado = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True
        )
        self._thread.start()

    def desconectar(self):
        """Desconecta o nó da rede, encerrando seu servidor HTTP."""
        if not self.conectado:
            return
        self.conectado = False
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=2)
            self._thread = None

    def reconectar(self):
        """Reconecta o nó à rede e sincroniza automaticamente sua cópia da cadeia."""
        self.conectar()
        return self.sincronizar()

    def registrar_peer(self, endereco_peer):
        """Adiciona o endereço de outro nó independente à lista de peers."""
        if endereco_peer != self.endereco:
            self.peers.add(endereco_peer)

    def minerar_e_adicionar(self, data):
        """Cria um novo bloco com Proof of Work e o adiciona à cadeia local."""
        with self._lock:
            block = self.blockchain.create_block(data)
            prefixo = '0' * self.blockchain.difficulty
            while not block.hash.startswith(prefixo):
                block.nonce += 1
                block.hash = block.calculate_hash()
            self.blockchain.append_block(block)
            return block

    def propagar_bloco(self, block):
        """Envia um bloco recém-criado para todos os peers conectados."""
        if not self.conectado:
            return []
        payload = json.dumps(block.to_dict()).encode('utf-8')
        alcancados = []
        for peer in list(self.peers):
            req = urllib.request.Request(
                f'{peer}/block',
                data=payload,
                headers={'Content-Type': 'application/json'},
                method='POST',
            )
            try:
                with urllib.request.urlopen(req, timeout=2) as resp:
                    if resp.status == 201:
                        alcancados.append(peer)
            except (urllib.error.URLError, TimeoutError, OSError):
                continue
        return alcancados

    def _buscar_cadeia_peer(self, peer):
        """Obtém e reconstrói a cadeia de blocos de um peer."""
        try:
            with urllib.request.urlopen(f'{peer}/chain', timeout=2) as resp:
                if resp.status != 200:
                    return None
                payload = json.loads(resp.read().decode('utf-8'))
            return [Block.from_dict(item) for item in payload.get('chain', [])]
        except (
            urllib.error.URLError,
            TimeoutError,
            OSError,
            ValueError,
            json.JSONDecodeError,
        ):
            return None

    def sincronizar(self):
        """Sincroniza a cópia local da Blockchain com os peers da rede.

        Seleciona a cadeia válida com maior trabalho acumulado (Proof of Work).
        Retorna True se a cadeia local foi atualizada, False caso contrário.
        """
        if not self.conectado:
            raise RuntimeError('Nó desconectado não pode sincronizar.')

        with self._lock:
            melhor_cadeia = self.blockchain.chain
            melhor_trabalho = calcular_trabalho_acumulado(
                melhor_cadeia, self.blockchain.difficulty
            )

        atualizada = False
        for peer in list(self.peers):
            candidata = self._buscar_cadeia_peer(peer)
            if candidata is None:
                continue
            if not self.blockchain.is_valid(candidata):
                continue
            trabalho_candidata = calcular_trabalho_acumulado(
                candidata, self.blockchain.difficulty
            )
            if trabalho_candidata > melhor_trabalho:
                melhor_cadeia = candidata
                melhor_trabalho = trabalho_candidata
                atualizada = True

        if atualizada:
            with self._lock:
                self.blockchain.chain = melhor_cadeia

        return atualizada

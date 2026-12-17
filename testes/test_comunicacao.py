
"""Testes automatizados da comunicação entre os nós."""

import unittest
import json
import urllib.request

from src.sincronizacao import NoRede


class TestComunicacao(unittest.TestCase):

    def setUp(self):
        self.nos = [
            NoRede("No-1", difficulty=2),
            NoRede("No-2", difficulty=2),
            NoRede("No-3", difficulty=2)
        ]

        for no in self.nos:
            self.addCleanup(no.desconectar)
            no.conectar()

        for origem in self.nos:
            for destino in self.nos:
                if origem != destino:
                    origem.registrar_peer(destino.endereco)

    def consultar_cadeia(self, no):
        with urllib.request.urlopen(
            f"{no.endereco}/chain", timeout=5
        ) as resposta:
            return json.load(resposta)["chain"]

    def test_tres_nos_independentes(self):
        enderecos = {no.endereco for no in self.nos}

        self.assertEqual(len(enderecos), 3)

        for no in self.nos:
            self.assertEqual(len(no.peers), 2)
            self.assertEqual(len(self.consultar_cadeia(no)), 1)

    def test_comunicacao_http(self):
        for no in self.nos:
            with urllib.request.urlopen(
                f"{no.endereco}/chain", timeout=5
            ) as resposta:
                self.assertEqual(resposta.status, 200)

                dados = json.load(resposta)

                self.assertEqual(dados["node_id"], no.node_id)
                self.assertIn("chain", dados)

    def test_propagacao_de_bloco(self):
        origem = self.nos[0]

        bloco = origem.minerar_e_adicionar("Teste de propagacao")
        alcancados = origem.propagar_bloco(bloco)

        self.assertEqual(len(alcancados), 2)

        for no in self.nos:
            cadeia = self.consultar_cadeia(no)

            self.assertEqual(len(cadeia), 2)
            self.assertEqual(cadeia[-1]["hash"], bloco.hash)

    def test_criacao_em_diferentes_nos(self):
        for no in self.nos:
            bloco = no.minerar_e_adicionar(
                f"Transacao do {no.node_id}"
            )

            alcancados = no.propagar_bloco(bloco)

            self.assertEqual(len(alcancados), 2)

        for no in self.nos:
            cadeia = self.consultar_cadeia(no)

            self.assertEqual(len(cadeia), 4)

    def test_consistencia_das_cadeias(self):
        for no in self.nos:
            bloco = no.minerar_e_adicionar(
                f"Bloco criado por {no.node_id}"
            )

            no.propagar_bloco(bloco)

        cadeias = [
            self.consultar_cadeia(no)
            for no in self.nos
        ]

        self.assertEqual(len(cadeias[0]), 4)
        self.assertEqual(cadeias[0], cadeias[1])
        self.assertEqual(cadeias[1], cadeias[2])

    def test_integridade_apos_propagacao(self):
        for no in self.nos:
            bloco = no.minerar_e_adicionar("Teste de integridade")
            no.propagar_bloco(bloco)

        for no in self.nos:
            self.assertEqual(len(self.consultar_cadeia(no)), 4)
            self.assertTrue(no.blockchain.is_valid())


if __name__ == "__main__":
    unittest.main(verbosity=2)

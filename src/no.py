
"""Parte 2: Comunicação e execução independente dos nós."""

import argparse
import json
import os

from .sincronizacao import NoRede


def exibir_menu():
    print("\n========== MENU ==========")
    print("1 - Criar e propagar bloco")
    print("2 - Consultar Blockchain local")
    print("3 - Listar peers cadastrados")
    print("4 - Sincronizar Blockchain")
    print("0 - Encerrar nó")


def main():
    parser = argparse.ArgumentParser(
        description="Nó independente da Blockchain distribuída"
    )

    parser.add_argument("--id", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--peers", nargs="*", default=[])
    parser.add_argument("--difficulty", type=int, default=2)

    args = parser.parse_args()

    no = NoRede(
        node_id=args.id,
        host=args.host,
        port=args.port,
        difficulty=args.difficulty
    )

    try:
        no.conectar()

        for peer in args.peers:
            no.registrar_peer(peer)

        print("\nNó iniciado com sucesso!")
        print(f"Identificação: {no.node_id}")
        print(f"Processo (PID): {os.getpid()}")
        print(f"Endereço: {no.endereco}")
        print(f"Peers cadastrados: {len(no.peers)}")

        while True:
            exibir_menu()
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                dados = input("Dados do bloco: ").strip()

                if not dados:
                    print("Informe dados válidos.")
                    continue

                try:
                    bloco = no.minerar_e_adicionar(dados)

                    print("\nBloco criado com sucesso!")
                    print(f"Índice: {bloco.index}")
                    print(f"Hash: {bloco.hash}")

                    alcancados = no.propagar_bloco(bloco)

                    print(
                        f"Propagação: {len(alcancados)}"
                        f"/{len(no.peers)} peers aceitaram o bloco."
                    )

                    for peer in sorted(no.peers):
                        if peer in alcancados:
                            print(f"[OK] {peer}")
                        else:
                            print(f"[FALHA] {peer}")

                except ValueError as erro:
                    print(f"Erro ao criar bloco: {erro}")

            elif opcao == "2":
                with no._lock:
                    cadeia = [
                        bloco.to_dict()
                        for bloco in no.blockchain.chain
                    ]

                print(f"\nTotal de blocos: {len(cadeia)}")

                print(json.dumps(
                    cadeia,
                    indent=4,
                    ensure_ascii=False
                ))

            elif opcao == "3":
                print("\nPeers cadastrados:")

                if not no.peers:
                    print("Nenhum peer cadastrado.")

                for peer in sorted(no.peers):
                    print(f"- {peer}")

            elif opcao == "4":
                atualizado = no.sincronizar()

                if atualizado:
                    print("Blockchain atualizada!")
                else:
                    print("Nenhuma atualização realizada.")

            elif opcao == "0":
                break

            else:
                print("Opção inválida.")

    except (KeyboardInterrupt, EOFError):
        print("\nEncerrando execução...")

    except OSError as erro:
        print(f"Erro de comunicação: {erro}")

    finally:
        no.desconectar()
        print("Nó desconectado.")


if __name__ == "__main__":
    main()

# Blockchain Distribuída (Sistemas Distribuídos)

**Disciplina:** Sistemas Distribuídos  
**Integrantes:**
- Adriano Robson Pereira Junior
- Guilherme Antonio Garcia do Nascimento
- Ianny Carolina Mendes Pereira
- Millena Lins dos Santos
- Vitor Feitosa Leite

Implementação simplificada de uma Blockchain em Python utilizando uma rede de nós independentes que mantêm cópias de um registro distribuído, com mecanismos de validação de integridade, consenso baseado em Proof of Work e sincronização após reconexão.

## Requisitos Atendidos

- Rede com pelo menos 3 nós independentes
- Blocos encadeados utilizando hash **SHA-256**
- Criação e propagação de novos blocos pela rede
- Consenso simplificado via **Proof of Work** e seleção da cadeia válida de maior trabalho acumulado
- Verificação de integridade e detecção de adulteração
- Desconexão, reconexão e sincronização automática de nós

## Arquitetura e Protocolo de Rede

Cada nó (`NoRede`) executa um servidor HTTP independente (`ThreadingHTTPServer`) mantendo sua própria cópia local da cadeia de blocos. Novos blocos minerados com Proof of Work são propagados via `POST /block` aos *peers* conectados. Quando um nó é desconectado e reconecta à rede, ele consulta os demais nós via `GET /chain`, valida cada cadeia recebida e adota a cadeia íntegra com maior trabalho acumulado.

## Estrutura do Repositório

- `blockchain.py`: define as classes `Block` (cálculo de hash SHA-256 e serialização) e `Blockchain` (bloco gênesis, criação/adição de blocos e detecção básica de erros).
- `validacao_integridade.py`: validação de formato/tipos dos campos, verificação individual de blocos (`validate_block`) e validação completa da cadeia (`validate_chain`), incluindo regras de Proof of Work.
- `sincronizacao.py`: implementa a classe `NoRede` com servidor HTTP independente por nó, conexão/desconexão/reconexão, propagação de blocos e sincronização pela cadeia válida de maior trabalho acumulado.
- `demonstracao_adulteracao.py`: demonstração prática de adulteração de um bloco e detecção pela verificação de integridade.
- `demonstracao_sincronizacao.py`: demonstração prática com 3 nós (`No-1`, `No-2`, `No-3`), desconexão de um nó, avanço da rede e sincronização automática após a reconexão.
- `test_blockchain.py`: testes unitários da estrutura base da blockchain.
- `teste_validacao.py`: testes unitários das regras de validação e detecção de adulteração/manipulação.
- `teste_sincronizacao.py`: testes unitários de desconexão, reconexão, consenso e sincronização entre nós.

## Pré-requisitos e Instalação

- **Python 3.10+** (utiliza apenas a biblioteca padrão do Python, sem dependências externas).

Clone o repositório e acesse a pasta do projeto:

```bash
cd blockchain-distribuida-sd
```

## Como Executar as Demonstrações

### 1. Adulteração e Detecção de Integridade
```bash
python3 demonstracao_adulteracao.py
```

### 2. Sincronização de Nós após Reconexão (3 nós)
```bash
python3 demonstracao_sincronizacao.py
```

*(No Windows, caso `python3` não seja reconhecido, utilize `python`.)*

**Saída esperada da demonstração de sincronização:**
```text
=== 1. Rede sincronizada com bloco #1 ===
  No-1 [CONECTADO] -> blocos=2, ultimo=#1 (...)
  No-2 [CONECTADO] -> blocos=2, ultimo=#1 (...)
  No-3 [CONECTADO] -> blocos=2, ultimo=#1 (...)

=== 2. No-3 desconectado da rede ===
  ...
  No-3 [DESCONECTADO] -> blocos=2, ultimo=#1 (...)

=== 3. No-1 e No-2 mineraram #2 e #3; No-3 ficou atrasado ===
  No-1 [CONECTADO] -> blocos=4, ultimo=#3 (...)
  No-2 [CONECTADO] -> blocos=4, ultimo=#3 (...)
  No-3 [DESCONECTADO] -> blocos=2, ultimo=#1 (...)

Reconexão do No-3 -> cadeia atualizada? True

=== 4. Após reconexão e sincronização do No-3 ===
  No-1 [CONECTADO] -> blocos=4, ultimo=#3 (...)
  No-2 [CONECTADO] -> blocos=4, ultimo=#3 (...)
  No-3 [CONECTADO] -> blocos=4, ultimo=#3 (...)

Consenso atingido entre os 3 nós? True
```

## Como Executar os Testes Automatizados

Para rodar toda a suíte de testes de uma vez:

```bash
python3 -m unittest discover -s . -p "test*.py" -v
```

Ou execute cada arquivo de teste separadamente:

```bash
python3 -m unittest test_blockchain.py -v
python3 -m unittest teste_validacao.py -v
python3 -m unittest teste_sincronizacao.py -v
```

**Saída esperada dos testes:** cada suíte deve finalizar exibindo `OK` para todos os casos executados (ex.: `Ran 4 tests ... OK` em `teste_sincronizacao.py`).

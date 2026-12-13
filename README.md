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
- `consenso.py`: implementa a mineração via Proof of Work (`minerar_bloco`, `verificar_proof_of_work`), o cálculo de trabalho acumulado (`calcular_trabalho_acumulado`) e a seleção da cadeia válida com maior trabalho acumulado (`selecionar_melhor_cadeia`).
- `validacao_integridade.py`: validação de formato/tipos dos campos, verificação individual de blocos (`validate_block`) e validação completa da cadeia (`validate_chain`), incluindo regras de Proof of Work.
- `sincronizacao.py`: implementa a classe `NoRede` com servidor HTTP independente por nó, conexão/desconexão/reconexão, propagação de blocos e sincronização pela cadeia válida de maior trabalho acumulado.
- `demonstracao_adulteracao.py`: demonstração prática de adulteração de um bloco e detecção pela verificação de integridade.
- `demonstracao_consenso.py`: demonstração prática da mineração (PoW) com diferentes dificuldades, cálculo de trabalho acumulado e resolução de *forks* rejeitando cadeias adulteradas.
- `demonstracao_sincronizacao.py`: demonstração prática com 3 nós (`No-1`, `No-2`, `No-3`), desconexão de um nó, avanço da rede e sincronização automática após a reconexão.
- `test_blockchain.py`: testes unitários da estrutura base da blockchain.
- `teste_consenso.py`: testes unitários do Proof of Work, trabalho acumulado e seleção da melhor cadeia.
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

### 2. Mineração (Proof of Work) e Consenso
```bash
python3 demonstracao_consenso.py
```

### 3. Sincronização de Nós após Reconexão (3 nós)
```bash
python3 demonstracao_sincronizacao.py
```

*(No Windows, caso `python3` não seja reconhecido, utilize `python`.)*

**Saída esperada da demonstração do consenso**
```text
=== 1. Demonstração do Proof of Work (PoW) ===
  Dificuldade 1 -> nonce=2      hash=03cdf0c84dbce3c3... (0.15 ms)
  Dificuldade 2 -> nonce=32     hash=00b5fbde563e01e0... (1.79 ms)
  Dificuldade 3 -> nonce=1797   hash=000f7306b1d27e7b... (81.36 ms)

=== 2. Trabalho acumulado e seleção da melhor cadeia ===
  Fork A (atual)   -> blocos=3, trabalho=512 , valida=True
  Fork B           -> blocos=4, trabalho=768 , valida=True
  Fork C           -> blocos=5, trabalho=1024, valida=False

Cadeia atual foi substituída? True
Cadeia vencedora: 4 blocos, trabalho=768, último dado='Fork B #3'
```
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
python3 -m unittest teste_consenso.py -v
python3 -m unittest teste_validacao.py -v
python3 -m unittest teste_sincronizacao.py -v
```

**Saída esperada dos testes:** cada suíte deve finalizar exibindo `OK` para todos os casos executados (ex.: `Ran 4 tests ... OK` em `teste_sincronizacao.py`).

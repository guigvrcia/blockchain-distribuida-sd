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


Os nós também podem ser executados em processos Python independentes, utilizando a interface de linha de comando disponibilizada em `no.py`. Cada nó possui um identificador, um endereço HTTP, uma porta de comunicação, uma lista de peers e sua própria cópia local da blockchain.

A comunicação ocorre por meio de requisições HTTP, utilizando o formato JSON para a transmissão dos dados. A topologia da rede permite que cada nó se comunique diretamente com os demais, sem a necessidade de um servidor central.

Os endpoints disponibilizados são:

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/chain` | Consultar a cadeia de blocos armazenada no nó. |
| POST | `/block` | Receber, validar e adicionar um novo bloco à cadeia local. |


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
- `no.py`: interface de linha de comando para execução de nós em processos independentes, permitindo criação e propagação de blocos, consulta da blockchain local, visualização dos peers e sincronização da cadeia.
- `demonstracao_comunicacao.py`: demonstração automatizada da comunicação HTTP entre três nós, criação de blocos em diferentes nós, propagação e verificação da consistência e integridade das cadeias.
- `teste_comunicacao.py`: testes automatizados da comunicação HTTP, inicialização de três instâncias de nós, propagação de blocos, criação distribuída, consistência e integridade das cadeias.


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

*(No Windows, caso `python3` não seja reconhecido, utilize `py` ou `python`, conforme a instalação do Python.)*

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


### 4. Comunicação e Propagação de Blocos (3 nós)

```bash
python3 demonstracao_comunicacao.py
```

A demonstração inicializa três servidores HTTP com portas atribuídas automaticamente, registra os peers e realiza a criação e propagação de um bloco por cada nó.

Ao final, verifica se todos os nós possuem cadeias idênticas e válidas.

**Saída esperada:**

```text
=== RESULTADO FINAL ===
Total de nos: 3
Blocos por no: 4
Cadeias identicas: True
Cadeias validas: True
Comunicacao demonstrada com sucesso!
```

Nesta demonstração, os três servidores HTTP são executados dentro de um único processo Python. Para executar os nós em processos independentes, siga as instruções da próxima seção.


## Execução de Nós em Processos Independentes

Para simular uma rede distribuída com três processos Python independentes, abra três terminais na pasta do projeto e execute os comandos abaixo.

### Terminal 1 — Nó 1

```bash
python3 no.py --id No-1 --port 5001 --peers http://127.0.0.1:5002 http://127.0.0.1:5003
```

### Terminal 2 — Nó 2

```bash
python3 no.py --id No-2 --port 5002 --peers http://127.0.0.1:5001 http://127.0.0.1:5003
```

### Terminal 3 — Nó 3

```bash
python3 no.py --id No-3 --port 5003 --peers http://127.0.0.1:5001 http://127.0.0.1:5002
```

No Windows, utilize `py` no lugar de `python3`, caso necessário.

Cada nó apresenta seu identificador, PID, endereço HTTP e quantidade de peers cadastrados.

### Menu de Operações

```text
1 - Criar e propagar bloco
2 - Consultar Blockchain local
3 - Listar peers cadastrados
4 - Sincronizar Blockchain
0 - Encerrar nó
```

### Roteiro de Verificação

1. Inicialize os três nós em terminais separados.
2. No Nó 1, selecione a opção 1 e informe o conteúdo do bloco.
3. Nos nós 2 e 3, selecione a opção 2 e verifique o recebimento do bloco.
4. Repita a criação de blocos utilizando os nós 2 e 3.
5. Consulte as cadeias dos três nós e compare os hashes e conteúdos dos blocos.

Ao final, cada nó deverá possuir quatro blocos: o bloco gênesis e os três blocos criados durante a execução.

### Consulta da Blockchain via HTTP

Com os três nós em execução, abra um quarto terminal e realize as consultas:

```bash
curl http://127.0.0.1:5001/chain
curl http://127.0.0.1:5002/chain
curl http://127.0.0.1:5003/chain
```

No Windows PowerShell, utilize `curl.exe` para executar as requisições.

As respostas são retornadas no formato JSON, contendo a identificação do nó, a dificuldade de mineração e sua cadeia de blocos.

Após a propagação bem-sucedida dos três blocos, as cadeias retornadas devem possuir conteúdos idênticos.

Para encerrar os processos, selecione a opção 0 em cada terminal.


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
python3 -m unittest teste_comunicacao.py -v
```

**Saída esperada dos testes:** cada suíte deve finalizar exibindo `OK` para todos os casos executados (ex.: `Ran 4 tests ... OK` em `teste_sincronizacao.py`).


### Resultados dos Testes Automatizados

| Módulo | Quantidade de testes | Resultado |
|---|---:|---|
| Estrutura da Blockchain | 5 | Aprovados |
| Mineração e consenso | 7 | Aprovados |
| Validação e integridade | 10 | Aprovados |
| Sincronização | 4 | Aprovados |
| Comunicação entre os nós | 6 | Aprovados |
| **Total** | **32** | **100% aprovados** |

A suíte completa foi executada em ambiente Windows, utilizando Python 3.14.7, com todos os 32 testes aprovados em 26,680 segundos.

Os testes automatizados de comunicação utilizam servidores HTTP distintos em um único processo Python. A execução em processos independentes foi validada adicionalmente por meio de testes manuais em três terminais.

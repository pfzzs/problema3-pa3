# Problema 3 — Quando chove, por onde se chega à UBS?

Repositório da solução do Problema 3. Sistema que modela o bairro Vila Nova Esperança como um grafo dinâmico de pontos e trechos de rua, com operações de consulta de alcance, menor tempo, rota, UBS mais próxima, pontos isolados e trechos críticos, respeitando alagamentos que mudam a cada chuva.

## Integrantes

1. Nome: Igor Cunha 
2. Nome: Isadora Amancio   
3. Nome: Joaquim Ferreira   
4. Nome: Pedro Fonseca  

## Linguagem e versão

- Linguagem: Python
- Versão: Python 3.11

## Organização do repositório

```
executar.txt
README.md
alternativa/   <- versão descartada (implementada, medida e descartada)
final/         <- versão final
testes/        <- arquivos de carga e casos de teste
medicoes/
  medicoes.csv <- medições (separado por ponto e vírgula)
```

`executar.txt`: primeira linha = comentário; segunda linha = versão alternativa; terceira linha = versão final. Cada linha contém o comando de execução da respectiva versão. O histórico de commits faz parte da entrega, e cada integrante faz commits com o próprio usuário.

## Contrato de operações (entrada/saída)

O programa lê um arquivo com uma operação por linha e escreve uma resposta por operação na saída padrão. O tempo gasto é escrito na saída de erro como `TEMPO_MS valor`. Linhas em branco e iniciadas por `#` são ignoradas.

| Operação | Significado | Respostas possíveis |
|----------|-------------|---------------------|
| `PONTO codigo` ou `PONTO codigo UBS` | Cadastra ponto (opcionalmente porta de UBS) | `OK`, `DUPLICADO` |
| `TRECHO a b minutos` | Cadastra trecho bidirecional entre a e b | `OK`, `NAOEXISTE`, `INVALIDO`, `DUPLICADO` |
| `ALAGA a b` | Marca trecho como alagado | `OK`, `NAOEXISTE`, `JA` |
| `LIBERA a b` | Libera trecho alagado | `OK`, `NAOEXISTE`, `JA` |
| `PASSOS a b` | Menor número de trechos de a até b | inteiro, `SEMCAMINHO`, `NAOEXISTE` |
| `TEMPO a b` | Menor tempo de caminhada (minutos) | inteiro, `SEMCAMINHO`, `NAOEXISTE` |
| `ROTA a b` | Menor tempo + pontos do caminho | `tempo ponto ponto ...`, `SEMCAMINHO`, `NAOEXISTE` |
| `UBSPROX a` | UBS mais próxima de a | `codigo minutos`, `NENHUMA`, `NAOEXISTE` |
| `ISOLADOS` | Pontos sem caminho para nenhuma UBS | `k` seguido de k códigos, um por linha |
| `CRITICOS` (extra) | Trechos cuja remoção desconecta regiões alcançáveis | `k` seguido de k linhas `a b` |

Regras: `PASSOS` e `TEMPO` de um ponto para ele mesmo respondem `0`; `ROTA` responde `0` seguido do próprio ponto; `UBSPROX` de uma UBS responde a ela mesma com `0`. Códigos são comparados caractere por caractere. Até 12 caracteres por código; tempo é inteiro de minutos.

## Como compilar e executar

Python é interpretado, então não há etapa de compilação. Os comandos de cada versão estão em `executar.txt` (no Windows `python`; no macOS/Linux `python3`). Todos são executados a partir da raiz do repositório:

```sh
# versão alternativa (descartada)
python alternativa/main.py <arquivo-entrada>

# versão final
python final/main.py <arquivo-entrada>
```

As respostas saem na saída padrão e o tempo das operações na saída de erro, como `TEMPO_MS valor`.

### Testes

```sh
python testes/test_estruturas.py
python testes/test_indice_pontos.py
python testes/test_operacoes.py

# croqui: compara a saída da final com as respostas calculadas à mão
python final/main.py testes/casos/croqui.txt 2>/dev/null | diff - testes/casos/croqui_esperado.txt
```

### Comandos que geram as tabelas do relatório

```sh
# roda as cargas de testes/arquivos/ 3 vezes em cada versão e grava medicoes/medicoes.csv
python3 testes/medir.py

# Tabela de medições (seção 5 do relatório): mediana das 3 execuções de cada carga
python3 testes/medir.py --tabela
```

## medicoes.csv

Cabeçalho e colunas: `arquivo;versao;execucao;tempo_ms;memoria_mb`. `versao` recebe `alternativa` ou `final`. Cada arquivo de carga é executado 3 vezes por versão; se não terminar em 5 minutos, registra-se `NAO_TERMINOU`.

## Método de medição de memória

- O que é medido: pico de memória residente (max RSS) do processo do programa.
- Ferramenta: `testes/medir.py`, que inicia cada execução como processo separado e, ao final, lê o `ru_maxrss` do processo com `os.wait4` (o mesmo valor que `/usr/bin/time -l` mostra no macOS). O valor é convertido para MB. Funciona em macOS e Linux.
- Momento da medição: pico durante toda a execução (leitura do arquivo, operações e escrita das respostas).
- O mesmo método é aplicado às duas versões (alternativa e final).

## Reutilização de código dos Problemas 1 e 2

Nenhum código dos Problemas 1 e 2 foi reaproveitado. As estruturas do núcleo (tabela hash, fila, heap e ordenação) foram escritas neste problema.

## Uso de IA

**Pedro Fonseca**

- **Perplexity:** apoio no entendimento dos algoritmos utilizados (BFS, Dijkstra, tabela hash), a partir de materiais encontrados na internet.
- **ChatGPT:** pesquisa sobre as estruturas de dados em Python e sobre o que é ou não permitido no núcleo pela regra de bibliotecas.
- **Claude:** correção de alguns bugs que não estava conseguindo resolver.

**Joaquim Ferreira**

- **Gemini:** Orientação na construção do algoritmo de Bellman-Ford para relaxamento de arestas sobre grafos em Python.
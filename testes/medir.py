"""Gera medicoes/medicoes.csv e a Tabela de medições do relatório.

Fica fora do núcleo, então pode usar bibliotecas prontas (subprocess, sorted...).

Uso (da raiz do repositório, em macOS ou Linux):
    python3 testes/medir.py            # roda as cargas e grava medicoes/medicoes.csv
    python3 testes/medir.py --tabela   # lê o CSV e imprime a tabela com as medianas

Método (o mesmo para as duas versões):
- tempo_ms: o valor TEMPO_MS que o próprio programa escreve na saída de erro
  (só o tempo das operações, sem a leitura do arquivo).
- memoria_mb: pico de memória residente (max RSS) do processo do programa,
  durante a execução inteira, lido do sistema operacional com os.wait4 ao
  final do processo.
- cada carga roda 3 vezes em cada versão; passou de 5 minutos, o processo é
  interrompido e as duas colunas recebem NAO_TERMINOU.
"""

import os
import signal
import subprocess
import sys
import tempfile
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_CARGAS = os.path.join(RAIZ, "testes", "arquivos")
ARQUIVO_CSV = os.path.join(RAIZ, "medicoes", "medicoes.csv")
VERSOES = [("alternativa", "alternativa/main.py"), ("final", "final/main.py")]
EXECUCOES = 3
LIMITE_S = 300
NAO_TERMINOU = "NAO_TERMINOU"


def pico_em_mb(uso):
    """ru_maxrss vem em bytes no macOS e em kilobytes no Linux."""
    if sys.platform == "darwin":
        return uso.ru_maxrss / (1024 * 1024)
    return uso.ru_maxrss / 1024


def executar(script, carga):
    """Roda uma vez; devolve (tempo_ms, memoria_mb) como texto."""
    with tempfile.TemporaryFile(mode="w+") as erro:
        processo = subprocess.Popen(
            [sys.executable, os.path.join(RAIZ, script), carga],
            stdout=subprocess.DEVNULL, stderr=erro, cwd=RAIZ,
        )
        inicio = time.monotonic()
        while True:
            pid, status, uso = os.wait4(processo.pid, os.WNOHANG)
            if pid != 0:
                break
            if time.monotonic() - inicio > LIMITE_S:
                os.kill(processo.pid, signal.SIGKILL)
                os.wait4(processo.pid, 0)
                processo.returncode = -9
                return NAO_TERMINOU, NAO_TERMINOU
            time.sleep(0.05)
        processo.returncode = status
        erro.seek(0)
        tempo = None
        for linha in erro:
            if linha.startswith("TEMPO_MS"):
                tempo = linha.split()[1]
        if tempo is None:
            raise RuntimeError("sem TEMPO_MS: %s %s" % (script, carga))
        return tempo, "%.1f" % pico_em_mb(uso)


def medir():
    cargas = sorted(f for f in os.listdir(PASTA_CARGAS) if f.endswith(".txt"))
    with open(ARQUIVO_CSV, "w", encoding="utf-8", newline="\n") as csv:
        csv.write("arquivo;versao;execucao;tempo_ms;memoria_mb\n")
        for carga in cargas:
            for versao, script in VERSOES:
                for execucao in range(1, EXECUCOES + 1):
                    tempo, memoria = executar(
                        script, os.path.join(PASTA_CARGAS, carga))
                    linha = "%s;%s;%d;%s;%s" % (
                        carga, versao, execucao, tempo, memoria)
                    csv.write(linha + "\n")
                    csv.flush()
                    print(linha, flush=True)


def mediana(valores):
    if NAO_TERMINOU in valores:
        return NAO_TERMINOU
    numeros = sorted(float(v) for v in valores)
    return numeros[len(numeros) // 2]


def tabela():
    """Tabela da seção 5 do relatório: mediana das 3 execuções."""
    dados = {}
    with open(ARQUIVO_CSV, encoding="utf-8") as csv:
        next(csv)
        for linha in csv:
            arquivo, versao, _, tempo, memoria = linha.strip().split(";")
            dados.setdefault((arquivo, versao), ([], []))
            dados[(arquivo, versao)][0].append(tempo)
            dados[(arquivo, versao)][1].append(memoria)

    def fmt(valor, casas):
        return valor if valor == NAO_TERMINOU else "%.*f" % (casas, valor)

    print("| arquivo | tempo alternativa (ms) | tempo final (ms) "
          "| memória alternativa (MB) | memória final (MB) |")
    print("|---|---|---|---|---|")
    for arquivo in sorted(set(a for a, _ in dados)):
        alt = dados.get((arquivo, "alternativa"), ([NAO_TERMINOU], [NAO_TERMINOU]))
        fin = dados.get((arquivo, "final"), ([NAO_TERMINOU], [NAO_TERMINOU]))
        print("| %s | %s | %s | %s | %s |" % (
            arquivo,
            fmt(mediana(alt[0]), 1), fmt(mediana(fin[0]), 1),
            fmt(mediana(alt[1]), 1), fmt(mediana(fin[1]), 1)))


if __name__ == "__main__":
    if "--tabela" in sys.argv:
        tabela()
    else:
        medir()

from final.nucleo.indice_pontos import TabelaHash, NAO_ENCONTRADO


class Trecho:

    def __init__(self, ponto_origem, ponto_destino, minutos, disponibilidade):
        self.ponto_origem = ponto_origem
        self.ponto_destino = ponto_destino
        self.minutos = minutos
        self.disponibilidade = disponibilidade


class Ponto:
    """Ponto do bairro (esquina, casa ou porta de UBS).

    Attributes:
        codigo: código do ponto (até 12 caracteres, sem espaços).
        eh_ubs: True se o ponto é a porta de uma UBS.
        conexoes: trechos que tocam este ponto (lista de adjacência).
        indice: posição do ponto em GrafoBairro.pontos, atribuída no
            cadastro. Permite indexar vetores de distância/visitados em
            O(1), sem precisar de pontos.index(ponto), que é O(n).
    """

    def __init__(self, codigo, eh_ubs):
        self.codigo = codigo
        self.eh_ubs = eh_ubs
        self.conexoes = []
        self.indice = -1


class GrafoBairro:
        """Bairro como grafo não direcionado com lista de adjacência.

        Os pontos ficam no vetor self.pontos, na ordem de cadastro, e a
        tabela hash self.indice_por_codigo traduz código -> posição nesse
        vetor. Assim buscar e cadastrar ponto custam O(1) em média, em vez
        de percorrer todos os pontos (O(n)) a cada operação.
        """

        def __init__(self):
            self.pontos = []
            self.indice_por_codigo = TabelaHash()

        def adicionar_ponto(self, ponto):
            """[R1 - PONTO] Cadastra o ponto se o código ainda não existe.

            Se o código já existe, nada é alterado: o ponto mantém o tipo
            (UBS ou não) do primeiro cadastro.

            Args:
                ponto: objeto Ponto a cadastrar.

            Returns:
                True se cadastrou; False se o código já existia (DUPLICADO).
            """
            if not self.indice_por_codigo.inserir(ponto.codigo, len(self.pontos)):
                return False
            ponto.indice = len(self.pontos)
            self.pontos.append(ponto)
            return True

        def buscar_ponto(self, codigo):
            """Devolve o Ponto com esse código, ou None se não existe.

            A comparação é exata, caractere por caractere ("ubs1" != "UBS1").
            """
            indice = self.indice_por_codigo.buscar(codigo)
            if indice == NAO_ENCONTRADO:
                return None
            return self.pontos[indice]

        def adicionar_trecho(self, codigo_origem, codigo_destino, minutos):
            """[R2 - TRECHO] Liga os dois pontos nos dois sentidos.

            O mesmo objeto Trecho entra na lista de conexões dos dois
            pontos, então alagar por um lado alaga pelo outro também.
            As validações do contrato ficam em main.py.
            """

            origem = self.buscar_ponto(codigo_origem)
            destino = self.buscar_ponto(codigo_destino)

            if origem is None or destino is None:
                return False

            trecho = Trecho(origem, destino, minutos, True)

            origem.conexoes.append(trecho)
            destino.conexoes.append(trecho)

            return True

        def buscar_trecho(self, codigo_a, codigo_b):
            """[R2 - TRECHO] Devolve o trecho entre a e b, em qualquer sentido.

            Única busca de trecho do sistema: TRECHO (DUPLICADO), ALAGA e
            LIBERA usam esta função.

            Percorre a lista de conexões do ponto que tem MENOS trechos.
            Custo O(min(grau(a), grau(b))); em um bairro, cada esquina tem
            poucos trechos, então na prática é quase constante.

            Returns:
                O Trecho, ou None se algum ponto não existe ou se não há
                trecho entre eles.
            """
            a = self.buscar_ponto(codigo_a)
            b = self.buscar_ponto(codigo_b)

            if a is None or b is None:
                return None

            if len(b.conexoes) < len(a.conexoes):
                a, b = b, a

            for trecho in a.conexoes:
                if trecho.ponto_origem is b or trecho.ponto_destino is b:
                    return trecho

            return None

        def alterar_disponibilidade(self, codigo_origem, codigo_destino, disponibilidade):
            """Muda o estado do trecho entre os dois pontos.

            Returns:
                True se o trecho existe (e foi alterado); False se não existe.
            """
            trecho = self.buscar_trecho(codigo_origem, codigo_destino)

            if trecho is None:
                return False

            trecho.disponibilidade = disponibilidade
            return True

        def _mudar_estado(self, codigo_a, codigo_b, disponivel):
            """Base de ALAGA e LIBERA, já com as respostas do contrato."""
            trecho = self.buscar_trecho(codigo_a, codigo_b)

            if trecho is None:
                return "NAOEXISTE"

            if trecho.disponibilidade == disponivel:
                return "JA"

            # O trecho continua no mapa; só deixa (ou volta a) ser usado.
            trecho.disponibilidade = disponivel
            return "OK"

        def alagar_trecho(self, codigo_a, codigo_b):
            """[R3 - ALAGA] Responde OK, NAOEXISTE ou JA (já estava alagado)."""
            return self._mudar_estado(codigo_a, codigo_b, False)

        def liberar_trecho(self, codigo_a, codigo_b):
            """[R3 - LIBERA] Responde OK, NAOEXISTE ou JA (já estava liberado)."""
            return self._mudar_estado(codigo_a, codigo_b, True)


if __name__ == "__main__":

     pass

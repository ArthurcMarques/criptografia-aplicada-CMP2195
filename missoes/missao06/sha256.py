"""SHA-256 implementado do zero (FIPS 180-4) para a missao 6 do SecureDocs.

Tem a mesma entrada e saida do hashlib.sha256: recebe bytes e devolve 32 bytes.

    from sha256 import sha256

    sha256(b"abc").digest()      # 32 bytes
    sha256(b"abc").hexdigest()   # mesmo hash em 64 caracteres hexadecimais

O algoritmo tem tres passos, um em cada secao do arquivo:
    1. preencher a mensagem ate um multiplo de 64 bytes
    2. expandir cada bloco de 64 bytes em 64 palavras de 32 bits
    3. comprimir cada bloco em 64 rodadas, atualizando o estado H0..H7
O hash final e o estado H0..H7 depois do ultimo bloco, escrito em bytes.

Projeto de estudo: num sistema real use o hashlib.
"""

MASCARA_32_BITS = 0xFFFFFFFF

# H0..H7: 32 primeiros bits da parte fracionaria da raiz quadrada dos 8 primeiros primos
H_INICIAL = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
]

# K0..K63: 32 primeiros bits da parte fracionaria da raiz cubica dos 64 primeiros primos
K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]


# ---------- operacoes com palavras de 32 bits ----------

def soma(*valores):
    """Soma modulo 2^32: o que passar de 32 bits e descartado."""
    return sum(valores) & MASCARA_32_BITS


def rotacao_direita(x, n):
    """Gira os bits de x n casas para a direita; o que sai pela direita volta pela esquerda."""
    return ((x >> n) | (x << (32 - n))) & MASCARA_32_BITS


def escolha(x, y, z):
    """Ch: onde o bit de x e 1, pega o bit de y; onde e 0, pega o de z."""
    return (x & y) ^ (~x & z)


def maioria(x, y, z):
    """Maj: cada bit do resultado e o valor que aparece em pelo menos 2 dos 3."""
    return (x & y) ^ (x & z) ^ (y & z)


# nomes iguais aos do FIPS 180-4: Sigma maiusculo nas rodadas, sigma minusculo na expansao

def Sigma0(a):
    return rotacao_direita(a, 2) ^ rotacao_direita(a, 13) ^ rotacao_direita(a, 22)


def Sigma1(e):
    return rotacao_direita(e, 6) ^ rotacao_direita(e, 11) ^ rotacao_direita(e, 25)


def sigma0(x):
    return rotacao_direita(x, 7) ^ rotacao_direita(x, 18) ^ (x >> 3)


def sigma1(x):
    return rotacao_direita(x, 17) ^ rotacao_direita(x, 19) ^ (x >> 10)


# ---------- passo 1: preenchimento (padding) ----------

def preencher(final_da_mensagem, tamanho_total_em_bytes):
    """Completa a mensagem ate fechar blocos de 64 bytes.

    Fica assim: mensagem + 0x80 + zeros + tamanho da mensagem em bits (8 bytes).
    O 0x80 e o bit 1 que marca onde a mensagem acaba. Os zeros sao so o
    necessario para sobrarem exatamente 8 bytes no fim do ultimo bloco.

    Recebe so o final da mensagem (o que nao chegou a fechar um bloco),
    porque os blocos completos ja foram processados. Por isso o tamanho
    total vem separado.
    """
    preenchido = final_da_mensagem + b"\x80"
    while len(preenchido) % 64 != 56:
        preenchido += b"\x00"
    tamanho_em_bits = tamanho_total_em_bytes * 8
    return preenchido + tamanho_em_bits.to_bytes(8, "big")


def dividir_em_blocos(dados):
    return [dados[i:i + 64] for i in range(0, len(dados), 64)]


# ---------- passo 2: expansao do bloco (message schedule) ----------

def expandir_bloco(bloco):
    """Transforma 64 bytes em 64 palavras de 32 bits (W0..W63)."""
    # W0..W15 sao o proprio bloco, de 4 em 4 bytes
    w = [int.from_bytes(bloco[i:i + 4], "big") for i in range(0, 64, 4)]
    # W16..W63 misturam palavras anteriores
    for t in range(16, 64):
        w.append(soma(sigma1(w[t - 2]), w[t - 7], sigma0(w[t - 15]), w[t - 16]))
    return w


# ---------- passo 3: compressao ----------

def rodada(a, b, c, d, e, f, g, h, k, w):
    """Uma das 64 rodadas: calcula T1 e T2 e empurra as variaveis uma posicao."""
    t1 = soma(h, Sigma1(e), escolha(e, f, g), k, w)
    t2 = soma(Sigma0(a), maioria(a, b, c))
    return soma(t1, t2), a, b, c, soma(d, t1), e, f, g


def comprimir(estado, bloco):
    """Processa um bloco de 64 bytes e devolve o novo estado H0..H7."""
    w = expandir_bloco(bloco)
    a, b, c, d, e, f, g, h = estado
    for t in range(64):
        a, b, c, d, e, f, g, h = rodada(a, b, c, d, e, f, g, h, K[t], w[t])
    # soma com o estado de antes do bloco
    return [soma(antes, depois) for antes, depois in zip(estado, (a, b, c, d, e, f, g, h))]


# ---------- mesma interface do hashlib ----------

def como_bytes(dados):
    # o hashlib tambem recusa str: o texto precisa virar bytes antes
    if isinstance(dados, str):
        raise TypeError("o texto precisa virar bytes antes do hash: use texto.encode('utf-8')")
    return bytes(memoryview(dados))


class SHA256:
    """Objeto de hash com os mesmos atributos e metodos do hashlib.sha256()."""

    name = "sha256"
    digest_size = 32
    block_size = 64

    def __init__(self, dados=b""):
        self.estado = list(H_INICIAL)
        self.pendente = b""        # final que ainda nao completou 64 bytes
        self.tamanho_total = 0     # bytes recebidos ate agora
        self.update(dados)

    def update(self, dados):
        """Acrescenta dados a mensagem. Pode ser chamado varias vezes."""
        dados = como_bytes(dados)
        self.tamanho_total += len(dados)

        dados = self.pendente + dados
        sobra = len(dados) % 64
        blocos_completos = dados[:len(dados) - sobra]
        self.pendente = dados[len(dados) - sobra:]

        for bloco in dividir_em_blocos(blocos_completos):
            self.estado = comprimir(self.estado, bloco)

    def digest(self):
        """Devolve o hash em 32 bytes. Nao altera o objeto."""
        estado = self.estado
        for bloco in dividir_em_blocos(preencher(self.pendente, self.tamanho_total)):
            estado = comprimir(estado, bloco)
        return b"".join(palavra.to_bytes(4, "big") for palavra in estado)

    def hexdigest(self):
        return self.digest().hex()

    def copy(self):
        copia = SHA256()
        copia.estado = list(self.estado)
        copia.pendente = self.pendente
        copia.tamanho_total = self.tamanho_total
        return copia


def sha256(dados=b""):
    """Mesmo uso de hashlib.sha256(dados)."""
    return SHA256(dados)


def sha256_arquivo(caminho):
    """Hash de um arquivo de qualquer tipo, lido em pedacos (como hashlib.file_digest)."""
    h = SHA256()
    with open(caminho, "rb") as arquivo:
        while True:
            pedaco = arquivo.read(64 * 1024)
            if not pedaco:
                break
            h.update(pedaco)
    return h

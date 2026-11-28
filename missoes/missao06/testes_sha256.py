import contextlib
import hashlib
import io
import os
import tempfile
from math import isqrt

from sha256 import H_INICIAL, K, SHA256, sha256, sha256_arquivo
from integridade import (bits_diferentes, inverter_bit, ler_hash_salvo, media_efeito_avalanche,
                         passo_a_passo, salvar_hash, verificar_integridade)


# 1. vetores oficiais do NIST (FIPS 180-4, exemplos do CSRC)
vetores = [
    (b"", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    (b"abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
    (b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
     "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"),
    (b"abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu",
     "cf5b16a778af8380036ce59e7b0492370b249b11e8f07a51afac45037afee9d1"),
]
for mensagem, esperado in vetores:
    assert sha256(mensagem).hexdigest() == esperado
print("vetores do NIST: ok")

print("um milhao de 'a' (demora alguns segundos)...")
assert sha256(b"a" * 1_000_000).hexdigest() == "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0"
print("um milhao de 'a': ok")


# 2. mesmo resultado do hashlib em todos os tamanhos ate 3 blocos
#    (55, 56, 63, 64, 119 e 120 bytes sao os casos de borda do preenchimento)
for tamanho in range(0, 200):
    dados = os.urandom(tamanho)
    assert sha256(dados).digest() == hashlib.sha256(dados).digest()
for tamanho in [1000, 4095, 4096, 4097, 50_000]:
    dados = os.urandom(tamanho)
    assert sha256(dados).digest() == hashlib.sha256(dados).digest()
print("igual ao hashlib em tamanhos de 0 a 199 bytes e maiores: ok")


# 3. mesma interface do hashlib
h_nosso = sha256(b"abc")
h_hashlib = hashlib.sha256(b"abc")
assert (h_nosso.name, h_nosso.digest_size, h_nosso.block_size) == \
       (h_hashlib.name, h_hashlib.digest_size, h_hashlib.block_size)
assert type(h_nosso.digest()) is bytes and len(h_nosso.digest()) == 32
assert h_nosso.hexdigest() == h_nosso.digest().hex()
assert h_nosso.digest() == h_nosso.digest()          # digest nao altera o objeto

# update em pedacos == tudo de uma vez
dados = os.urandom(300)
for tamanho_pedaco in [1, 7, 63, 64, 65, 200]:
    h = SHA256()
    for i in range(0, len(dados), tamanho_pedaco):
        h.update(dados[i:i + tamanho_pedaco])
    assert h.digest() == hashlib.sha256(dados).digest()

# copy fica independente do original
h = sha256(b"contrato ")
copia = h.copy()
h.update(b"original")
copia.update(b"alterado")
assert h.digest() == hashlib.sha256(b"contrato original").digest()
assert copia.digest() == hashlib.sha256(b"contrato alterado").digest()

# aceita bytearray e memoryview e recusa str, como o hashlib
assert sha256(bytearray(b"abc")).digest() == sha256(memoryview(b"abc")).digest() == h_nosso.digest()
for funcao in (sha256, hashlib.sha256):
    try:
        funcao("abc")
        assert False, "deveria recusar str"
    except TypeError:
        pass
print("mesma interface do hashlib (update, digest, hexdigest, copy): ok")


# 4. as constantes saem das raizes dos primos
def raiz_cubica_inteira(n):
    x = 1 << ((n.bit_length() + 2) // 3)
    while x ** 3 > n:
        x = (2 * x + n // (x * x)) // 3
    while (x + 1) ** 3 <= n:
        x += 1
    return x


primos = [n for n in range(2, 320) if all(n % d for d in range(2, isqrt(n) + 1))][:64]
assert [isqrt(p << 64) & 0xFFFFFFFF for p in primos[:8]] == H_INICIAL
assert [raiz_cubica_inteira(p << 96) & 0xFFFFFFFF for p in primos] == K
print("H0..H7 e K0..K63 conferem com as raizes dos primos: ok")


# 5. integridade de arquivos
pasta = tempfile.mkdtemp()
contrato = os.path.join(pasta, "contrato.pdf")
conteudo = b"%PDF-1.4 Contrato TechSecure - valor R$ 100.000,00 " + os.urandom(5000)
with open(contrato, "wb") as f:
    f.write(conteudo)

assert sha256_arquivo(contrato).digest() == hashlib.sha256(conteudo).digest()
with open(contrato, "rb") as f:
    assert sha256_arquivo(contrato).digest() == hashlib.file_digest(f, "sha256").digest()

valor, caminho_hash = salvar_hash(contrato)
assert ler_hash_salvo(caminho_hash) == valor
assert verificar_integridade(contrato, valor)
assert verificar_integridade(contrato, valor.upper())
assert sha256_arquivo(contrato).digest() == sha256_arquivo(contrato).digest()   # sempre o mesmo hash
print("integridade: arquivo sem alteracao e aceito: ok")


# 6. adulteracao
with open(contrato, "wb") as f:
    f.write(conteudo.replace(b"100.000", b"900.000"))
assert not verificar_integridade(contrato, valor)

with open(contrato, "wb") as f:
    f.write(conteudo + b"\n")
assert not verificar_integridade(contrato, valor)

with open(contrato, "wb") as f:
    f.write(conteudo[:-1])
assert not verificar_integridade(contrato, valor)

with open(contrato, "wb") as f:
    f.write(inverter_bit(conteudo, 4000))
assert not verificar_integridade(contrato, valor)

with open(contrato, "wb") as f:
    f.write(conteudo)
assert verificar_integridade(contrato, valor)     # voltou ao original, voltou a ser aceito

os.remove(contrato)
os.remove(caminho_hash)
os.rmdir(pasta)
print("adulteracao: troca de valor, byte a mais, byte a menos e 1 bit trocado sao detectados: ok")

# trocar qualquer um dos bits da mensagem sempre muda o hash
mensagem = b"Contrato TechSecure - valor R$ 100.000,00"
original = sha256(mensagem).digest()
hashes = {original}
for posicao in range(len(mensagem) * 8):
    alterado = sha256(inverter_bit(mensagem, posicao)).digest()
    assert alterado != original
    hashes.add(alterado)
assert len(hashes) == len(mensagem) * 8 + 1      # todos diferentes entre si

# efeito avalanche: em media metade dos 256 bits muda
media = media_efeito_avalanche(mensagem)
assert 118 < media < 138
assert bits_diferentes(original, original) == 0
print(f"efeito avalanche: em media {media:.1f} de 256 bits mudam: ok")


# 7. o passo a passo chega no mesmo hash (a saida dele nao aparece aqui)
with contextlib.redirect_stdout(io.StringIO()):
    for mensagem in [b"", b"abc", b"x" * 100]:
        assert passo_a_passo(mensagem) == hashlib.sha256(mensagem).hexdigest()
print("passo a passo: ok")

print()
print("todos os testes passaram")

from dsa import *

p, q, g = gerar_parametros()
x, y = gerar_chaves(p, q, g)
msg = b"documento secreto"

assert p.bit_length() == 2048 and q.bit_length() == 256
assert (p - 1) % q == 0 and pow(g, q, p) == 1

ass = assinar(msg, x, p, q, g)
assert verificar(msg, ass, y, p, q, g)
assert not verificar(msg + b"!", ass, y, p, q, g)
assert not verificar(msg, (ass[0], ass[1] + 1), y, p, q, g)

x2, y2 = gerar_chaves(p, q, g)
assert not verificar(msg, ass, y2, p, q, g)

a1 = assinar(b"A", x, p, q, g, k=999)
a2 = assinar(b"B", x, p, q, g, k=999)
assert ataque_k_repetido(b"A", a1, b"B", a2, q) == x

# compara com a biblioteca cryptography (OpenSSL)
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import dsa as cdsa
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature, decode_dss_signature

nums = cdsa.DSAPublicNumbers(y, cdsa.DSAParameterNumbers(p, q, g))
nums.public_key().verify(encode_dss_signature(*ass), msg, hashes.SHA256())
priv = cdsa.DSAPrivateNumbers(x, nums).private_key()
r, s = decode_dss_signature(priv.sign(msg, hashes.SHA256()))
assert verificar(msg, (r, s), y, p, q, g)

print("todos os testes passaram")

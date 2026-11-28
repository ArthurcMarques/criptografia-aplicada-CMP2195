"""Integridade e adulteracao de documentos com o SHA-256 feito na mao (missao 6).

Rodando direto abre um menu:
    1 - hash de um texto
    2 - salvar o hash de um arquivo (cria <arquivo>.sha256)
    3 - verificar a integridade de um arquivo
    4 - demonstracao de adulteracao
    5 - SHA-256 passo a passo

O hashlib aparece so para conferir que o resultado e o mesmo.
"""
import hashlib
import os

from sha256 import (H_INICIAL, K, comprimir, dividir_em_blocos, expandir_bloco,
                    preencher, rodada, sha256, sha256_arquivo, soma)


# ---------- integridade ----------

def salvar_hash(caminho_arquivo):
    """Grava o hash em <arquivo>.sha256, no mesmo formato do comando sha256sum."""
    valor = sha256_arquivo(caminho_arquivo).hexdigest()
    caminho_hash = caminho_arquivo + ".sha256"
    with open(caminho_hash, "w", newline="\n") as f:
        f.write(valor + "  " + os.path.basename(caminho_arquivo) + "\n")
    return valor, caminho_hash


def ler_hash_salvo(caminho_hash):
    with open(caminho_hash) as f:
        return f.read().split()[0].lower()


def verificar_integridade(caminho_arquivo, hash_esperado):
    """True se o arquivo ainda tem o hash que foi salvo antes."""
    return sha256_arquivo(caminho_arquivo).hexdigest() == hash_esperado.strip().lower()


# ---------- adulteracao ----------

def inverter_bit(dados, posicao):
    """Copia dos dados com um unico bit trocado (posicao 0 = bit mais alto do 1o byte)."""
    alterado = bytearray(dados)
    alterado[posicao // 8] ^= 0x80 >> (posicao % 8)
    return bytes(alterado)


def bits_diferentes(hash1, hash2):
    return (int.from_bytes(hash1, "big") ^ int.from_bytes(hash2, "big")).bit_count()


def media_efeito_avalanche(mensagem):
    """Inverte cada bit da mensagem, um por vez, e devolve a media de bits que mudam no hash."""
    original = sha256(mensagem).digest()
    total_bits = len(mensagem) * 8
    mudancas = 0
    for posicao in range(total_bits):
        mudancas += bits_diferentes(original, sha256(inverter_bit(mensagem, posicao)).digest())
    return mudancas / total_bits


def demonstracao():
    contrato = b"Contrato TechSecure - valor R$ 100.000,00"
    original = sha256(contrato).digest()
    print("contrato original:", contrato.decode())
    print("hash:             ", original.hex())

    alteracoes = [
        ("valor trocado", contrato.replace(b"100.000", b"900.000")),
        ("so uma letra minuscula", contrato.replace(b"TechSecure", b"techSecure")),
        ("um espaco a mais no final", contrato + b" "),
        ("um unico bit trocado (C -> B)", inverter_bit(contrato, 7)),
    ]
    for descricao, alterado in alteracoes:
        novo = sha256(alterado).digest()
        print()
        print(descricao + ":", alterado.decode())
        print("hash:", novo.hex())
        print("bits diferentes do original:", bits_diferentes(original, novo), "de 256")
        print("ADULTERACAO DETECTADA" if novo != original else "hash igual (nao detectou)")

    print()
    media = media_efeito_avalanche(contrato)
    print("efeito avalanche: trocando cada um dos", len(contrato) * 8, "bits do contrato,")
    print(f"um por vez, mudam em media {media:.1f} dos 256 bits do hash ({media / 256:.1%})")


# ---------- passo a passo ----------

def palavras_hex(palavras):
    return " ".join(f"{p:08x}" for p in palavras)


def passo_a_passo(mensagem):
    print("mensagem:", mensagem)
    print("tamanho:", len(mensagem), "bytes =", len(mensagem) * 8, "bits")

    print()
    print("PASSO 1 - preenchimento: mensagem + 80 + zeros + tamanho em bits")
    preenchido = preencher(mensagem, len(mensagem))
    for i in range(0, len(preenchido), 16):
        print("  ", preenchido[i:i + 16].hex(" "))
    blocos = dividir_em_blocos(preenchido)
    print("total:", len(preenchido), "bytes =", len(blocos), "bloco(s) de 64 bytes")

    estado = list(H_INICIAL)
    print()
    print("estado inicial H0..H7:")
    print("  ", palavras_hex(estado))

    for numero, bloco in enumerate(blocos, 1):
        print()
        print(f"===== bloco {numero} de {len(blocos)} =====")
        print("PASSO 2 - expansao: W0..W15 vem do bloco, W16..W63 sao calculadas")
        w = expandir_bloco(bloco)
        for i in range(0, 64, 8):
            print(f"  W{i:<2}..W{i + 7:<2}", palavras_hex(w[i:i + 8]))

        print()
        print("PASSO 3 - 64 rodadas")
        print(" t  " + " ".join(f"{letra:<8}" for letra in "abcdefgh").rstrip())
        a, b, c, d, e, f, g, h = estado
        for t in range(64):
            a, b, c, d, e, f, g, h = rodada(a, b, c, d, e, f, g, h, K[t], w[t])
            print(f"{t:2}  " + palavras_hex((a, b, c, d, e, f, g, h)))

        estado = [soma(antes, depois) for antes, depois in zip(estado, (a, b, c, d, e, f, g, h))]
        print("novo estado = estado anterior + (a..h):")
        print("  ", palavras_hex(estado))

    resultado = "".join(f"{p:08x}" for p in estado)
    print()
    print("SHA-256:", resultado)
    print("hashlib:", hashlib.sha256(mensagem).hexdigest())
    return resultado


# ---------- menu ----------

def pedir_arquivo(texto, padrao=None):
    if padrao:
        nome = input(texto + " [" + padrao + "]: ").strip().strip('"')
        return nome or padrao
    return input(texto + ": ").strip().strip('"')


def menu_texto():
    texto = input("texto: ").encode("utf-8")
    print("nosso SHA-256:", sha256(texto).hexdigest())
    print("hashlib:      ", hashlib.sha256(texto).hexdigest())


def menu_salvar_hash():
    caminho = pedir_arquivo("arquivo (ex: contrato.pdf)")
    valor, caminho_hash = salvar_hash(caminho)
    print("SHA-256:", valor)
    print("hash salvo em", caminho_hash)


def menu_verificar():
    caminho = pedir_arquivo("arquivo que sera verificado")
    resposta = pedir_arquivo("arquivo com o hash, ou o proprio hash", caminho + ".sha256")
    if len(resposta) == 64 and all(c in "0123456789abcdefABCDEF" for c in resposta):
        esperado = resposta
    else:
        esperado = ler_hash_salvo(resposta)
    print("hash esperado:", esperado.lower())
    print("hash atual:   ", sha256_arquivo(caminho).hexdigest())
    if verificar_integridade(caminho, esperado):
        print("INTEGRO: o arquivo e igual ao original")
    else:
        print("ADULTERADO: o arquivo mudou depois que o hash foi calculado")


def menu_passo_a_passo():
    print("use um texto curto (ate 55 caracteres cabe em um bloco so)")
    passo_a_passo(input("texto: ").encode("utf-8"))


if __name__ == "__main__":
    while True:
        print()
        print("=== SHA-256 - SecureDocs ===")
        print("1 - hash de um texto")
        print("2 - salvar o hash de um arquivo")
        print("3 - verificar integridade de um arquivo")
        print("4 - demonstracao de adulteracao")
        print("5 - SHA-256 passo a passo")
        print("0 - sair")
        op = input("> ").strip()
        try:
            if op == "1":
                menu_texto()
            elif op == "2":
                menu_salvar_hash()
            elif op == "3":
                menu_verificar()
            elif op == "4":
                demonstracao()
            elif op == "5":
                menu_passo_a_passo()
            elif op == "0":
                break
            else:
                print("opcao invalida")
        except FileNotFoundError as e:
            print("arquivo nao encontrado:", e.filename)
        except (IndexError, ValueError):
            print("arquivo de hash invalido")

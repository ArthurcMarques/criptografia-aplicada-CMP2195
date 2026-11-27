import hashlib
import os
import secrets


def eh_primo(n, rodadas=40):
    # Miller-Rabin
    if n < 2:
        return False
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rodadas):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def primo_aleatorio(bits):
    while True:
        n = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if eh_primo(n):
            return n


def gerar_parametros(L=2048, N=256):
    q = primo_aleatorio(N)
    # p = q*m + 1, assim q divide p-1
    while True:
        m = secrets.randbits(L - N) | (1 << (L - N - 1))
        p = q * m + 1
        if p.bit_length() == L and eh_primo(p):
            break
    h = 2
    g = pow(h, (p - 1) // q, p)
    while g == 1:
        h += 1
        g = pow(h, (p - 1) // q, p)
    return p, q, g


def gerar_chaves(p, q, g):
    x = secrets.randbelow(q - 1) + 1
    y = pow(g, x, p)
    return x, y


def hash_msg(msg, q):
    # Substituir pela função hash feita pelo Henrique
    z = int.from_bytes(hashlib.sha256(msg).digest(), "big")
    # se q tiver menos bits que o hash, pega so os bits da esquerda
    return z >> max(0, 256 - q.bit_length())


def assinar(msg, x, p, q, g, k=None):
    z = hash_msg(msg, q)
    while True:
        if k is None:
            k_usado = secrets.randbelow(q - 1) + 1
        else:
            k_usado = k  # so pra testar o ataque, nao usar assim
        r = pow(g, k_usado, p) % q
        s = pow(k_usado, -1, q) * (z + x * r) % q
        if r != 0 and s != 0:
            return r, s


def verificar(msg, assinatura, y, p, q, g):
    r, s = assinatura
    if not (0 < r < q and 0 < s < q):
        return False
    z = hash_msg(msg, q)
    w = pow(s, -1, q)
    u1 = z * w % q
    u2 = r * w % q
    v = pow(g, u1, p) * pow(y, u2, p) % p % q
    return v == r


def ataque_k_repetido(msg1, ass1, msg2, ass2, q):
    # mesmo k nas duas assinaturas -> mesmo r -> da pra achar x
    r, s1 = ass1
    _, s2 = ass2
    z1 = hash_msg(msg1, q)
    z2 = hash_msg(msg2, q)
    k = (z1 - z2) * pow(s1 - s2, -1, q) % q
    x = (s1 * k - z1) * pow(r, -1, q) % q
    return x


def salvar_numeros(nome, numeros):
    with open(nome, "w") as f:
        for n in numeros:
            f.write(hex(n) + "\n")


def ler_numeros(nome):
    with open(nome) as f:
        return [int(linha, 16) for linha in f if linha.strip()]


def pedir_arquivo(texto, padrao=None):
    if padrao:
        nome = input(texto + " [" + padrao + "]: ").strip().strip('"')
        return nome or padrao
    return input(texto + ": ").strip().strip('"')


def pedir_mensagem():
    print("1 - digitar o texto")
    print("2 - usar um arquivo")
    op = input("> ").strip()
    if op == "1":
        return input("texto: ").encode("utf-8"), None
    caminho = pedir_arquivo("arquivo que sera usado (ex: contrato.pdf)")
    with open(caminho, "rb") as f:
        return f.read(), caminho


def mostrar_assinatura(r, s):
    print("r =", hex(r))
    print("    r = (g^k mod p) mod q")
    print("    vem do numero aleatorio k. na verificacao o programa")
    print("    recalcula esse valor e compara com o r recebido")
    print("s =", hex(s))
    print("    s = k^-1 * (hash + x*r) mod q")
    print("    junta o hash do documento com a chave privada x,")
    print("    por isso muda se o documento ou a chave mudarem")


def pedir_nome(texto):
    while True:
        nome = input(texto + ": ").strip().lower().replace(" ", "_")
        if nome:
            return nome
        print("digite um nome")


def menu_gerar_chaves():
    nome = pedir_nome("nome do dono das chaves (ex: alice)")
    arq_priv = nome + "_priv.txt"
    arq_pub = nome + "_pub.txt"
    if os.path.exists(arq_priv) or os.path.exists(arq_pub):
        print("ja existem chaves de", nome + ". se continuar, elas serao apagadas")
        print("e as assinaturas feitas com elas nao vao mais ser verificadas")
        if input("continuar? (s/n): ").strip().lower() != "s":
            print("cancelado")
            return
    print("gerando parametros, pode demorar alguns segundos...")
    p, q, g = gerar_parametros()
    x, y = gerar_chaves(p, q, g)
    salvar_numeros(arq_priv, [p, q, g, x])
    salvar_numeros(arq_pub, [p, q, g, y])
    print("chave privada salva em", arq_priv, "(nao compartilhar)")
    print("chave publica salva em", arq_pub)


def menu_assinar():
    nome = pedir_nome("quem vai assinar")
    p, q, g, x = ler_numeros(nome + "_priv.txt")
    msg, caminho = pedir_mensagem()
    if caminho:
        padrao = caminho + "." + nome + ".assinatura"
    else:
        padrao = "assinatura_" + nome + ".txt"
    saida = pedir_arquivo("onde salvar a assinatura", padrao)
    r, s = assinar(msg, x, p, q, g)
    salvar_numeros(saida, [r, s])
    print()
    mostrar_assinatura(r, s)
    print()
    print("assinatura salva em", saida)


def menu_verificar():
    nome = pedir_nome("quem deveria ter assinado")
    p, q, g, y = ler_numeros(nome + "_pub.txt")
    msg, caminho = pedir_mensagem()
    if caminho:
        padrao = caminho + "." + nome + ".assinatura"
    else:
        padrao = "assinatura_" + nome + ".txt"
    r, s = ler_numeros(pedir_arquivo("arquivo da assinatura", padrao))
    if verificar(msg, (r, s), y, p, q, g):
        print("ASSINATURA VALIDA: o documento foi assinado por", nome)
    else:
        print("ASSINATURA INVALIDA: documento alterado ou nao foi", nome, "que assinou")


def demonstracao():
    print("gerando parametros...")
    p, q, g = gerar_parametros()
    x, y = gerar_chaves(p, q, g)
    x_eva, y_eva = gerar_chaves(p, q, g)

    contrato = b"Contrato TechSecure - valor R$ 100.000,00"
    ass = assinar(contrato, x, p, q, g)
    mostrar_assinatura(ass[0], ass[1])

    alterado = contrato.replace(b"100.000", b"900.000")
    print("contrato original:", verificar(contrato, ass, y, p, q, g))
    print("contrato alterado:", verificar(alterado, ass, y, p, q, g))
    print("chave publica da Eva:", verificar(contrato, ass, y_eva, p, q, g))
    print("Eva assinando como Alice:", verificar(contrato, assinar(contrato, x_eva, p, q, g), y, p, q, g))

    a1 = assinar(b"contrato A", x, p, q, g, k=12345)
    a2 = assinar(b"contrato B", x, p, q, g, k=12345)
    x_achado = ataque_k_repetido(b"contrato A", a1, b"contrato B", a2, q)
    print("ataque do k repetido achou a chave:", x_achado == x)


if __name__ == "__main__":
    while True:
        print()
        print("=== DSA - SecureDocs ===")
        print("1 - gerar chaves")
        print("2 - assinar")
        print("3 - verificar assinatura")
        print("4 - demonstracao")
        print("0 - sair")
        op = input("> ").strip()
        try:
            if op == "1":
                menu_gerar_chaves()
            elif op == "2":
                menu_assinar()
            elif op == "3":
                menu_verificar()
            elif op == "4":
                demonstracao()
            elif op == "0":
                break
            else:
                print("opcao invalida")
        except FileNotFoundError as e:
            print("arquivo nao encontrado:", e.filename)
            print("(se for chave, gere as chaves dessa pessoa na opcao 1)")
        except ValueError:
            print("arquivo de chave ou assinatura invalido")
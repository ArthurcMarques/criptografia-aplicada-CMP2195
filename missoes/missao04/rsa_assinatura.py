# =====================================================================
#  RSA – ASSINATURA DIGITAL (SecureDocs, Missão 6)
#  Fluxo: Documento → Hash → Assinatura com chave privada
#         Documento + Assinatura + Chave pública → Verificação
# =====================================================================

from sha256 import sha256 as sha256_henrique
import os
import secrets   # aleatório criptograficamente seguro (NÃO usar o módulo random)


def principal():

    # ---------- PREPARATIVOS ----------
    tamanho_chave_bits = 2048          # tamanho de n em bits
    expoente_publico = 65537           # padrão da indústria (primo, rápido)

    # Gera o par de chaves. A pública vai para todo mundo, a privada fica só com quem assina.
    chave_publica, chave_privada = gerar_chaves(tamanho_chave_bits, expoente_publico)
    #  chave_publica = (n, e)
    #  chave_privada = (n, d)
    # Esses foram os preparativos.

    # ---------- ASSINATURA (lado de quem ENVIA o contrato) ----------
    # Se ainda não existir um contrato.txt na pasta, cria um de exemplo para a demonstração.
    if not os.path.exists("contrato.txt"):
        salvar_arquivo("contrato.txt", "Contrato: pagar R$ 1.000,00".encode("utf-8"))

    contrato = ler_arquivo("contrato.txt")              # bytes do documento
    assinatura = assinar(contrato, chave_privada)
    salvar_arquivo("contrato.sig", assinatura)          # vai junto com o contrato

    # ---------- VERIFICAÇÃO (lado de quem RECEBE o contrato) ----------
    contrato_recebido = ler_arquivo("contrato.txt")
    assinatura_recebida = ler_arquivo("contrato.sig")
    assinatura_valida = verificar(contrato_recebido, assinatura_recebida, chave_publica)

    if assinatura_valida:
        print("Assinatura válida: contrato íntegro e assinado pelo dono da chave.")
    else:
        print("Assinatura INVÁLIDA: contrato alterado ou assinante diferente.")

    # ---------- TESTES DE ADULTERAÇÃO (para o relatório) ----------
    executar_testes(chave_publica, chave_privada)


# =====================================================================
#  GERAÇÃO DE CHAVES
# =====================================================================
def gerar_chaves(tamanho_chave_bits, expoente_publico):

    # Cada primo tem metade dos bits de n, para que p·q tenha o tamanho pedido.
    bits_de_cada_primo = tamanho_chave_bits // 2

    while True:   # "repita ... até" (Python não tem; usamos while True + break)
        primo_p = gerar_primo(bits_de_cada_primo)
        primo_q = gerar_primo(bits_de_cada_primo)

        # φ(n) = (p−1)(q−1): quantidade de números menores que n coprimos com n.
        phi_de_n = (primo_p - 1) * (primo_q - 1)

        # e precisa ser coprimo de φ(n), senão o inverso d não existe.
        mdc_e_phi = mdc(expoente_publico, phi_de_n)

        if primo_p != primo_q and mdc_e_phi == 1 and (primo_p * primo_q).bit_length() == tamanho_chave_bits:
            break

    modulo_n = primo_p * primo_q            # parte pública e privada

    # d é o número que "desfaz" e: e·d ≡ 1 (mod φ(n)).
    expoente_privado = inverso_modular(expoente_publico, phi_de_n)

    # p, q e φ(n) não são mais necessários e NÃO podem vazar (quem tem p e q calcula d).
    del primo_p, primo_q, phi_de_n

    return (modulo_n, expoente_publico), (modulo_n, expoente_privado)


# =====================================================================
#  ASSINAR
# =====================================================================
def assinar(documento, chave_privada):

    modulo_n, expoente_privado = chave_privada

    # 1) Resume o documento em 32 bytes (função do colega do SHA-256).
    hash_documento = sha256(documento)

    # 2) Monta o bloco no formato PKCS#1 v1.5, do mesmo tamanho de n.
    tamanho_n_bytes = quantidade_de_bytes(modulo_n)
    mensagem_codificada = codificar_pkcs1(hash_documento, tamanho_n_bytes)

    # 3) Transforma o bloco de bytes em um número inteiro (o RSA só opera com números).
    mensagem_numero = bytes_para_inteiro(mensagem_codificada)

    # 4) A assinatura em si: s = m^d mod n. Só quem tem d consegue fazer isso.
    assinatura_numero = potencia_modular(mensagem_numero, expoente_privado, modulo_n)

    return inteiro_para_bytes(assinatura_numero, tamanho_n_bytes)


# =====================================================================
#  VERIFICAR
# =====================================================================
def verificar(documento, assinatura, chave_publica):

    modulo_n, expoente_publico = chave_publica
    tamanho_n_bytes = quantidade_de_bytes(modulo_n)
    if len(assinatura) != tamanho_n_bytes:
        return False
    assinatura_numero = bytes_para_inteiro(assinatura)

    # Uma assinatura fora do intervalo [0, n) não pode ter sido gerada por esta chave.
    if assinatura_numero >= modulo_n:
        return False

    # 1) "Destrava" a assinatura com a chave pública: m' = s^e mod n.
    mensagem_recuperada = potencia_modular(assinatura_numero, expoente_publico, modulo_n)

    # 2) Refaz, por conta própria, o que o remetente deveria ter assinado.
    hash_documento = sha256(documento)
    mensagem_esperada = bytes_para_inteiro(codificar_pkcs1(hash_documento, tamanho_n_bytes))

    # 3) Se as duas batem: o documento não mudou E foi assinado com a privada par desta pública.
    return mensagem_recuperada == mensagem_esperada


# =====================================================================
#  CODIFICAÇÃO PKCS#1 v1.5  (evita o ataque ao "RSA puro")
#  Formato: 00 | 01 | FF FF ... FF | 00 | prefixo_sha256 | hash
# =====================================================================
def codificar_pkcs1(hash_documento, tamanho_n_bytes):

    # Prefixo fixo de 19 bytes que identifica "isto é um hash SHA-256".
    prefixo_sha256 = bytes.fromhex("3031300d060960864801650304020105000420")

    identificador_e_hash = prefixo_sha256 + hash_documento      # 19 + 32 = 51 bytes

    # O que sobra do tamanho de n é preenchido com FF (descontando os 3 bytes fixos 00, 01, 00).
    quantidade_de_FF = tamanho_n_bytes - len(identificador_e_hash) - 3

    if quantidade_de_FF < 8:
        raise ValueError("Chave pequena demais para SHA-256")

    return b"\x00" + b"\x01" + (b"\xff" * quantidade_de_FF) + b"\x00" + identificador_e_hash


# =====================================================================
#  NÚMEROS PRIMOS
# =====================================================================
def gerar_primo(quantidade_bits):

    while True:
        # Aleatório CRIPTOGRAFICAMENTE seguro (imprevisível), não um random comum.
        candidato = secrets.randbits(quantidade_bits)

        candidato = candidato | (1 << (quantidade_bits - 1))   # liga o bit mais alto: tamanho exato
        candidato = candidato | 1                              # liga o bit mais baixo: ímpar

        if eh_provavel_primo(candidato, 40):                   # 40 rodadas: erro ≤ (1/4)^40
            return candidato


def eh_provavel_primo(numero, quantidade_rodadas):     # Teste de Miller-Rabin

    # Casos triviais
    if numero < 2:
        return False
    if numero == 2 or numero == 3:
        return True
    if numero % 2 == 0:
        return False

    # Escreve numero − 1 como 2^expoente_de_dois · parte_impar
    parte_impar = numero - 1
    expoente_de_dois = 0
    while parte_impar % 2 == 0:
        parte_impar = parte_impar // 2
        expoente_de_dois = expoente_de_dois + 1

    for _ in range(quantidade_rodadas):

        base_teste = 2 + secrets.randbelow(numero - 3)        # aleatório entre 2 e numero − 2
        valor = potencia_modular(base_teste, parte_impar, numero)

        # Se começa em 1 ou em −1 (n−1), esta base não acusa nada: próxima rodada.
        if valor == 1 or valor == numero - 1:
            continue

        # Eleva ao quadrado procurando chegar em n−1.
        encontrou_menos_um = False
        for _ in range(expoente_de_dois - 1):
            valor = potencia_modular(valor, 2, numero)
            if valor == numero - 1:
                encontrou_menos_um = True
                break

        # Nunca passou por n−1: a base_teste PROVA que o número é composto.
        if not encontrou_menos_um:
            return False

    return True      # sobreviveu a todas as rodadas: primo com altíssima probabilidade


# =====================================================================
#  FERRAMENTAS MATEMÁTICAS
# =====================================================================
def potencia_modular(base, expoente, modulo):     # calcula base^expoente mod modulo

    # Lê o expoente bit a bit: eleva a base ao quadrado a cada passo
    # e multiplica no resultado quando o bit atual é 1.
    resultado = 1
    base = base % modulo

    while expoente > 0:
        if expoente % 2 == 1:                          # bit atual = 1
            resultado = (resultado * base) % modulo
        base = (base * base) % modulo                  # prepara a próxima potência de 2
        expoente = expoente // 2                       # descarta o bit já usado

    return resultado


def mdc(a, b):                                     # Euclides simples
    while b != 0:
        resto = a % b
        a = b
        b = resto
    return a


def mdc_estendido(a, b):                           # devolve (mdc, x, y) com a·x + b·y = mdc
    if b == 0:
        return (a, 1, 0)

    mdc_resultado, x_anterior, y_anterior = mdc_estendido(b, a % b)

    coeficiente_x = y_anterior
    coeficiente_y = x_anterior - (a // b) * y_anterior

    return (mdc_resultado, coeficiente_x, coeficiente_y)


def inverso_modular(numero, modulo):               # acha d tal que numero·d ≡ 1 (mod modulo)

    mdc_resultado, coeficiente_x, coeficiente_y = mdc_estendido(numero, modulo)

    if mdc_resultado != 1:
        raise ValueError("Não existe inverso: os números não são coprimos")

    return coeficiente_x % modulo                  # % garante resultado positivo


# =====================================================================
#  FUNÇÕES AUXILIARES (bytes, arquivos, hash)
# =====================================================================
def sha256(documento):
    # Usa a implementação SHA-256 do Henrique.
    # Precisa receber bytes e devolver os 32 bytes do hash.
    return sha256_henrique(documento).digest()


def quantidade_de_bytes(numero):
    return (numero.bit_length() + 7) // 8          # arredonda os bits para cima em bytes


def bytes_para_inteiro(dados):
    return int.from_bytes(dados, "big")


def inteiro_para_bytes(numero, tamanho):
    return numero.to_bytes(tamanho, "big")


def ler_arquivo(caminho):
    with open(caminho, "rb") as arquivo:
        return arquivo.read()


def salvar_arquivo(caminho, dados):
    with open(caminho, "wb") as arquivo:
        arquivo.write(dados)


def inverter_um_bit(dados):
    copia = bytearray(dados)
    copia[-1] = copia[-1] ^ 1                      # troca o último bit do último byte
    return bytes(copia)


def mostrar(nome_teste, resultado):
    print(f"  {nome_teste:<30} → {resultado}")


# =====================================================================
#  TESTES DE ADULTERAÇÃO E ATAQUE (material do relatório)
# =====================================================================
def executar_testes(chave_publica, chave_privada):

    print("\nTestes:")

    documento_original = "Contrato: pagar R$ 1.000,00".encode("utf-8")
    assinatura_original = assinar(documento_original, chave_privada)

    # Teste 1 – caso normal
    mostrar("Original", verificar(documento_original, assinatura_original, chave_publica))          # esperado: True

    # Teste 2 – documento alterado (integridade)
    documento_alterado = "Contrato: pagar R$ 9.000,00".encode("utf-8")
    mostrar("Doc. alterado", verificar(documento_alterado, assinatura_original, chave_publica))     # esperado: False

    # Teste 3 – assinatura alterada (1 bit trocado)
    assinatura_alterada = inverter_um_bit(assinatura_original)
    mostrar("Assin. alterada", verificar(documento_original, assinatura_alterada, chave_publica))   # esperado: False

    # Teste 4 – chave pública de outra pessoa (autenticidade)
    chave_publica_outra, chave_privada_outra = gerar_chaves(2048, 65537)
    mostrar("Outra chave", verificar(documento_original, assinatura_original, chave_publica_outra)) # esperado: False

    # Teste 5 – ataque ao RSA SEM padding (propriedade multiplicativa)
    # Com s1 = m1^d e s2 = m2^d, um atacante calcula s1·s2 = (m1·m2)^d,
    # uma assinatura válida de m1·m2 sem nunca ter tocado na chave privada.
    modulo_n, expoente_privado = chave_privada
    modulo_n, expoente_publico = chave_publica
    mensagem_1 = 2
    mensagem_2 = 3
    assinatura_1 = potencia_modular(mensagem_1, expoente_privado, modulo_n)
    assinatura_2 = potencia_modular(mensagem_2, expoente_privado, modulo_n)
    assinatura_forjada = (assinatura_1 * assinatura_2) % modulo_n
    forjou = potencia_modular(assinatura_forjada, expoente_publico, modulo_n) == mensagem_1 * mensagem_2
    mostrar("Forja sem padding", forjou)                                                            # esperado: True (prova a falha)

    # Teste 6 – conferência com números pequenos (feito à mão)
    # p=61, q=53 → n=3233, φ=3120, e=17 → d deve ser 2753
    mostrar("Inverso 17 mod 3120 = 2753", inverso_modular(17, 3120) == 2753)                        # esperado: True
    mostrar("65^17 mod 3233 = 2790", potencia_modular(65, 17, 3233) == 2790)                        # esperado: True


if __name__ == "__main__":
    principal()

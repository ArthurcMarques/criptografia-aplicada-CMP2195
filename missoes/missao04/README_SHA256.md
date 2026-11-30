# SHA-256 - SecureDocs (Missão 6)

Implementação do SHA-256 em Python, feita do zero a partir do padrão FIPS 180-4, junto com os testes de integridade e de adulteração de documentos.

A missão 6 pede o fluxo `Documento -> Hash -> Assinatura com chave privada`. O hash é o primeiro passo: tanto o DSA quanto o RSA não assinam o documento inteiro, assinam o resumo de 256 bits que o SHA-256 produz. Por isso a implementação tem exatamente a mesma entrada e saída do `hashlib.sha256` (recebe `bytes`, devolve 32 bytes) e pode substituir o `hashlib` nas assinaturas sem mudar mais nada.

Nenhuma biblioteca é usada no algoritmo. O `hashlib` aparece só para conferir que o resultado é o mesmo.

## Arquivos

`sha256.py` tem o algoritmo e a interface igual à do `hashlib`. É o arquivo que as assinaturas importam.

`integridade.py` usa o `sha256.py` para os testes de integridade e adulteração. Rodando ele direto, abre um menu.

`testes_sha256.py` testa tudo com `assert`.

## Como rodar

Precisa de Python 3.11 ou mais novo e não precisa instalar nada.

```
python integridade.py
python testes_sha256.py
```

O teste demora alguns segundos por causa do vetor oficial de um milhão de letras "a" (ver "Limitações").

## Como usar no lugar do hashlib

| hashlib | nosso |
|---|---|
| `import hashlib` | `from sha256 import sha256` |
| `hashlib.sha256(msg).digest()` | `sha256(msg).digest()` |
| `hashlib.sha256(msg).hexdigest()` | `sha256(msg).hexdigest()` |
| `h = hashlib.sha256()` e `h.update(pedaco)` | `h = sha256()` e `h.update(pedaco)` |
| `hashlib.file_digest(f, "sha256")` | `sha256_arquivo(caminho)` |

O objeto também tem `copy()`, `name`, `digest_size` e `block_size`, iguais aos do `hashlib`. Assim como no `hashlib`, texto (`str`) é recusado com `TypeError`: precisa virar bytes antes, com `texto.encode("utf-8")`.

No DSA, a troca é na função `hash_msg` do `dsa.py`:

```python
from sha256 import sha256

def hash_msg(msg, q):
    z = int.from_bytes(sha256(msg).digest(), "big")
    return z >> max(0, 256 - q.bit_length())
```

Com essa troca o `testes.py` do DSA continua passando, inclusive a parte que confere as assinaturas com a biblioteca `cryptography` (OpenSSL). Ou seja, uma assinatura feita com o nosso SHA-256 é aceita pelo OpenSSL e vice-versa. No RSA a troca é a mesma: onde estiver `hashlib.sha256(...)`, passa a ser `sha256(...)`.

## Menu

O `integridade.py` abre um menu com seis opções:

1. **Hash de um texto**: mostra o nosso resultado e o do `hashlib` lado a lado.
2. **Salvar o hash de um arquivo**: calcula o SHA-256 de qualquer arquivo (PDF, Word, imagem) e salva em `<arquivo>.sha256`, por exemplo `contrato.pdf.sha256`. O formato é o mesmo do comando `sha256sum`, então `sha256sum -c contrato.pdf.sha256` também confere o arquivo.
3. **Verificar integridade**: recalcula o hash do arquivo e compara com o que foi salvo. Aceita o arquivo `.sha256` ou o próprio hash digitado. Responde `INTEGRO` ou `ADULTERADO`.
4. **Demonstração de adulteração**: altera o contrato de quatro jeitos e mostra o hash de cada versão (resultados na seção "Testes").
5. **Passo a passo**: mostra o preenchimento, as 64 palavras da expansão, as 64 rodadas e o hash final de um texto curto. Serve para acompanhar a seção "Descrição do algoritmo" com os números na tela.
0. Sair.

## Referencial teórico

### Função hash

Uma função hash criptográfica transforma uma entrada de qualquer tamanho em uma saída de tamanho fixo, chamada de resumo (*digest*). No SHA-256 a saída tem sempre 256 bits, seja a entrada uma palavra ou um arquivo de 1 GB.

Para servir em criptografia, ela precisa de cinco propriedades:

- **Determinística**: a mesma entrada sempre dá o mesmo hash.
- **Resistência à pré-imagem**: dado um hash, não dá para descobrir uma entrada que gere ele. É uma função de mão única.
- **Resistência à segunda pré-imagem**: dado um documento, não dá para achar outro documento com o mesmo hash. É isso que impede trocar o contrato por outro sem que a assinatura deixe de valer.
- **Resistência à colisão**: não dá para achar dois documentos quaisquer com o mesmo hash.
- **Efeito avalanche**: mudar um único bit da entrada muda, em média, metade dos bits da saída, sem nenhum padrão.

Como existem infinitas entradas e só 2^256 saídas, colisões existem. O que a função garante é que achar uma não é viável: por força bruta, achar uma pré-imagem custa em torno de 2^256 tentativas, e uma colisão em torno de 2^128 (pelo paradoxo do aniversário). Os dois números estão muito além do que qualquer computador consegue.

### Hash e integridade

Se o SecureDocs guardar o hash de um contrato no momento do envio, basta recalcular o hash depois e comparar. Hash igual quer dizer documento igual; qualquer alteração, por menor que seja, dá um hash diferente. Isso responde a uma das perguntas do problema: "se um documento armazenado foi adulterado".

Só que o hash sozinho não diz quem enviou o documento. Quem altera o contrato também pode recalcular o hash e trocar o valor salvo. Por isso a missão 6 junta o hash com a assinatura: o hash garante a integridade, e a assinatura com a chave privada garante quem foi o autor (autenticidade e não repúdio, explicados no README do DSA).

Assinar o hash em vez do documento também tem uma vantagem prática: as contas da assinatura são feitas sobre um número de 256 bits, então custam o mesmo para um contrato de 1 KB ou de 1 GB.

### Histórico

O SHA-256 faz parte da família SHA-2, projetada pela NSA e publicada pelo NIST no padrão FIPS 180-2, de 2002. A versão atual é o FIPS 180-4, de 2015, que é a usada aqui.

As funções anteriores foram quebradas. Em 2004 Xiaoyun Wang e colegas mostraram como gerar colisões no MD5 em pouco tempo. Em 2017 o Google e o CWI Amsterdam publicaram dois PDFs diferentes com o mesmo SHA-1 (ataque SHAttered). O SHA-256 continua sem ataque prático conhecido e é usado em certificados digitais, no TLS e no Bitcoin. Em 2015 o NIST também publicou o SHA-3 (FIPS 202), que funciona de forma totalmente diferente e fica como alternativa caso algum dia apareça um problema na família SHA-2.

### Construção de Merkle-Damgård

O SHA-256 segue a construção de Merkle-Damgård (Merkle e Damgård, 1989): a mensagem é dividida em blocos de tamanho fixo, e um estado interno de 256 bits passa por todos eles. Cada bloco é misturado ao estado por uma função de compressão, e o estado depois do último bloco é o hash.

```
H_inicial -> [comprimir bloco 1] -> [comprimir bloco 2] -> ... -> [comprimir último bloco] -> hash
```

O tamanho da mensagem entra no último bloco (é o fim do preenchimento). Com isso duas mensagens de tamanhos diferentes nunca terminam no mesmo bloco final. Merkle e Damgård provaram que, se a função de compressão resiste a colisões, a função hash inteira também resiste.

## Descrição do algoritmo

### Notação

Todas as contas são feitas com palavras de 32 bits, lidas em *big-endian* (o byte mais significativo primeiro).

| Operação | No código | O que faz |
|---|---|---|
| `x + y` | `soma(x, y)` | soma módulo 2^32: o que passa de 32 bits é descartado |
| `ROTR^n(x)` | `rotacao_direita(x, n)` | gira os bits n casas para a direita; o que sai de um lado entra do outro |
| `SHR^n(x)` | `x >> n` | desloca n casas para a direita; entram zeros |
| `Ch(x, y, z)` | `escolha(x, y, z)` | `(x AND y) XOR (NOT x AND z)`: onde x tem 1, pega o bit de y; onde tem 0, pega o de z |
| `Maj(x, y, z)` | `maioria(x, y, z)` | `(x AND y) XOR (x AND z) XOR (y AND z)`: cada bit é o que aparece em pelo menos 2 dos 3 |
| `Σ0(a)` | `Sigma0(a)` | `ROTR^2(a) XOR ROTR^13(a) XOR ROTR^22(a)` |
| `Σ1(e)` | `Sigma1(e)` | `ROTR^6(e) XOR ROTR^11(e) XOR ROTR^25(e)` |
| `σ0(x)` | `sigma0(x)` | `ROTR^7(x) XOR ROTR^18(x) XOR SHR^3(x)` |
| `σ1(x)` | `sigma1(x)` | `ROTR^17(x) XOR ROTR^19(x) XOR SHR^10(x)` |

Os nomes `Sigma0`, `Sigma1`, `sigma0` e `sigma1` ficaram iguais aos do FIPS 180-4 para facilitar comparar o código com o padrão. As maiúsculas são usadas nas rodadas e as minúsculas na expansão.

A mistura de operações é o que torna a função difícil de inverter. A soma módulo 2^32 não é linear quando se olha bit a bit (por causa do "vai um"), o XOR não é linear quando se olha como número, e as rotações espalham cada bit para várias posições.

### Constantes

O estado inicial `H0..H7` são os 32 primeiros bits da parte fracionária da raiz quadrada dos 8 primeiros primos (2, 3, 5, ..., 19). As 64 constantes `K0..K63` vêm da raiz cúbica dos 64 primeiros primos (2, 3, 5, ..., 311). Por exemplo:

```
√2 = 1,41421356...
0,41421356... × 2^32 = 1779033703,95...  ->  1779033703 = 0x6a09e667 = H0
```

Esses números são chamados de *nothing up my sleeve* ("nada na manga"): como qualquer um pode recalcular de onde vieram, ninguém consegue ter escondido uma fraqueza neles. O `testes_sha256.py` recalcula as 72 constantes a partir dos primos e confere com as do código.

### Passo 1: preenchimento (padding)

A mensagem precisa virar um número inteiro de blocos de 64 bytes (512 bits). O preenchimento é sempre feito, mesmo que a mensagem já tenha um tamanho múltiplo de 64:

1. Acrescenta o byte `0x80` (o bit `1` seguido de sete `0`), que marca onde a mensagem acaba.
2. Acrescenta bytes `0x00` até sobrarem exatamente 8 bytes para fechar o bloco.
3. Acrescenta o tamanho da mensagem **em bits**, em 8 bytes.

Exemplo com a mensagem `abc` (3 bytes = 24 bits = `0x18`):

```
61 62 63 80 00 00 00 00 00 00 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 18
 a  b  c  ^ início dos zeros                ^ tamanho = 24 bits
```

Como o `0x80` e o tamanho ocupam 9 bytes, uma mensagem de até 55 bytes cabe em um bloco. A partir de 56 bytes não sobra espaço para o tamanho e o preenchimento cria um segundo bloco. Esses tamanhos (55, 56, 63, 64, 119, 120) são os casos de borda, e os testes passam por todos.

### Passo 2: expansão (message schedule)

Cada bloco de 64 bytes vira 64 palavras de 32 bits, `W0..W63`:

- `W0..W15` são o próprio bloco, de 4 em 4 bytes.
- `W16..W63` são calculadas a partir das anteriores: `Wt = σ1(Wt-2) + Wt-7 + σ0(Wt-15) + Wt-16`

Assim cada bit do bloco influencia várias das 64 palavras que vão entrar nas rodadas. No exemplo `abc`, `W0 = 61626380` (os bytes `a b c 80`), `W15 = 00000018` (o tamanho) e as calculadas começam com `W16 = 61626380`, `W17 = 000f0000`.

### Passo 3: compressão (64 rodadas)

O estado atual `H0..H7` é copiado em oito variáveis `a, b, c, d, e, f, g, h`. Em cada uma das 64 rodadas (t = 0 a 63):

```
T1 = h + Σ1(e) + Ch(e, f, g) + Kt + Wt
T2 = Σ0(a) + Maj(a, b, c)

h = g
g = f
f = e
e = d + T1
d = c
c = b
b = a
a = T1 + T2
```

Ou seja, a cada rodada as variáveis andam uma posição, e só `a` e `e` recebem valores novos. O `T1` mistura a palavra `Wt` do bloco e a constante `Kt`, e o `T2` mistura o lado de `a`.

Depois das 64 rodadas, o resultado é somado ao estado de antes do bloco:

```
H0 = H0 + a,  H1 = H1 + b,  ...,  H7 = H7 + h
```

Essa soma final (chamada de Davies-Meyer) é o que impede de voltar as rodadas: mesmo sabendo o estado final, não dá para separar o que veio do estado anterior e o que veio das rodadas.

Exemplo `abc` (todos os valores podem ser vistos no menu, opção 5):

```
 t  a        b        c        d        e        f        g        h
 0  5d6aebcd 6a09e667 bb67ae85 3c6ef372 fa2a4622 510e527f 9b05688c 1f83d9ab
 1  5a6ad9ad 5d6aebcd 6a09e667 bb67ae85 78ce7989 fa2a4622 510e527f 9b05688c
...
63  506e3058 d39a2165 04d24d6c b85e2ce9 5ef50f24 fb121210 948d25b6 961f4894
```

Na rodada 0 dá para ver o deslocamento: o `b` novo é o `a` antigo (`6a09e667` = H0), o `c` novo é o `b` antigo, e assim por diante.

### Resultado

O hash é o estado `H0..H7` depois do último bloco, cada palavra escrita em 4 bytes, totalizando 32 bytes:

```
abc -> ba7816bf 8f01cfea 414140de 5dae2223 b00361a3 96177a9c b410ff61 f20015ad
```

Esse é o valor oficial do exemplo do NIST para `abc`.

### Processamento em partes

Assim como no `hashlib`, a mensagem pode chegar em pedaços (`update` várias vezes), o que permite calcular o hash de um arquivo grande sem carregar ele inteiro na memória. A classe guarda três coisas: o estado `H0..H7`, o pedaço final que ainda não completou 64 bytes e o tamanho total recebido. A cada `update`, os blocos completos são comprimidos na hora e o resto fica esperando. O preenchimento só é feito no `digest()`, sobre o pedaço que sobrou, usando o tamanho total. O `digest()` trabalha numa cópia do estado, então dá para continuar chamando `update` depois, como no `hashlib`.

## Código

As funções principais, na ordem dos passos:

| Função | O que faz |
|---|---|
| `preencher(final, tamanho_total)` | passo 1: `0x80`, zeros e tamanho em bits |
| `dividir_em_blocos(dados)` | separa em blocos de 64 bytes |
| `expandir_bloco(bloco)` | passo 2: devolve `W0..W63` |
| `rodada(a, ..., h, k, w)` | uma rodada: calcula T1 e T2 e desloca as variáveis |
| `comprimir(estado, bloco)` | passo 3: 64 rodadas e a soma com o estado anterior |
| `SHA256` / `sha256(dados)` | objeto com `update`, `digest`, `hexdigest` e `copy` |
| `sha256_arquivo(caminho)` | hash de um arquivo lido em pedaços de 64 KB |

E as do `integridade.py`:

| Função | O que faz |
|---|---|
| `salvar_hash(caminho)` | grava `<arquivo>.sha256` |
| `verificar_integridade(caminho, hash)` | True se o arquivo ainda tem aquele hash |
| `inverter_bit(dados, posicao)` | cópia dos dados com um único bit trocado |
| `bits_diferentes(hash1, hash2)` | quantos dos 256 bits mudaram |
| `media_efeito_avalanche(msg)` | troca cada bit da mensagem, um por vez, e tira a média |
| `passo_a_passo(msg)` | imprime todos os valores intermediários |

O núcleo do algoritmo, copiado do `sha256.py` (sem as docstrings):

```python
def preencher(final_da_mensagem, tamanho_total_em_bytes):
    preenchido = final_da_mensagem + b"\x80"
    while len(preenchido) % 64 != 56:
        preenchido += b"\x00"
    tamanho_em_bits = tamanho_total_em_bytes * 8
    return preenchido + tamanho_em_bits.to_bytes(8, "big")


def expandir_bloco(bloco):
    # W0..W15 sao o proprio bloco, de 4 em 4 bytes
    w = [int.from_bytes(bloco[i:i + 4], "big") for i in range(0, 64, 4)]
    # W16..W63 misturam palavras anteriores
    for t in range(16, 64):
        w.append(soma(sigma1(w[t - 2]), w[t - 7], sigma0(w[t - 15]), w[t - 16]))
    return w


def rodada(a, b, c, d, e, f, g, h, k, w):
    t1 = soma(h, Sigma1(e), escolha(e, f, g), k, w)
    t2 = soma(Sigma0(a), maioria(a, b, c))
    return soma(t1, t2), a, b, c, soma(d, t1), e, f, g


def comprimir(estado, bloco):
    w = expandir_bloco(bloco)
    a, b, c, d, e, f, g, h = estado
    for t in range(64):
        a, b, c, d, e, f, g, h = rodada(a, b, c, d, e, f, g, h, K[t], w[t])
    # soma com o estado de antes do bloco
    return [soma(antes, depois) for antes, depois in zip(estado, (a, b, c, d, e, f, g, h))]
```

## Testes

O `testes_sha256.py` confere:

- **Vetores oficiais do NIST**: mensagem vazia, `abc`, as mensagens de 56 e 112 bytes do padrão e um milhão de letras "a".
- **Igualdade com o `hashlib`**: dados aleatórios de todos os tamanhos de 0 a 199 bytes (todos os casos de borda do preenchimento) e alguns maiores.
- **Mesma interface do `hashlib`**: `update` em pedaços de vários tamanhos dá o mesmo hash que tudo de uma vez; `copy` fica independente do original; `digest` pode ser chamado de novo sem mudar o resultado; `bytearray` e `memoryview` são aceitos e `str` é recusado, igual ao `hashlib`.
- **Constantes**: `H0..H7` e `K0..K63` batem com as raízes dos primos.
- **Integridade**: o hash de um arquivo é igual ao do `hashlib.file_digest`; o arquivo `.sha256` salvo é lido de volta; um arquivo sem alteração é aceito.
- **Adulteração**: é detectado quando o valor do contrato muda, quando sobra um byte a mais, quando falta um byte e quando um único bit é trocado. Ao voltar o arquivo original, ele é aceito de novo.
- **Todo bit importa**: trocando cada um dos 328 bits do contrato, um de cada vez, os 328 hashes são todos diferentes do original e diferentes entre si.
- **Efeito avalanche**: a média de bits que mudam no hash fica perto de 128 (metade de 256).
- **Passo a passo**: o modo didático chega no mesmo hash do `hashlib`.

Se tudo der certo, aparece `todos os testes passaram`.

### Resultado da demonstração de adulteração

Contrato original: `Contrato TechSecure - valor R$ 100.000,00`

| Alteração | Hash (início) | Bits diferentes |
|---|---|---|
| nenhuma (original) | `2617a49e50ed6f53...` | 0 de 256 |
| valor trocado para R$ 900.000,00 | `936682a67143e6c5...` | 123 de 256 |
| `TechSecure` virou `techSecure` | `ce02a822b80ab8b6...` | 118 de 256 |
| um espaço a mais no final | `ac8bf6ca5e114e22...` | 120 de 256 |
| um único bit trocado (`C` virou `B`) | `2e93e0935e0d65ac...` | 135 de 256 |

Trocando cada um dos 328 bits do contrato, um por vez, mudaram em média **128,3 dos 256 bits do hash (50,1%)**. É o efeito avalanche: uma alteração mínima no documento gera um hash que não tem nenhuma relação com o original, então não dá para fazer uma alteração "pequena" que passe despercebida.

## Limitações

O código é para estudo. Python puro é lento para esse tipo de conta: o nosso SHA-256 leva de 5 a 10 segundos por MB, enquanto o `hashlib` (escrito em C, normalmente usando o OpenSSL) faz o mesmo em cerca de 1 milissegundo. Para contratos de alguns KB a diferença não aparece, mas num sistema real o certo é usar o `hashlib`.

O hash só detecta adulteração se o hash de referência for confiável. Se o atacante puder trocar o documento **e** o arquivo `.sha256`, nada é detectado. Por isso o hash precisa ser assinado (DSA ou RSA), que é o objetivo da missão.

O SHA-256 não deve ser usado como código de autenticação na forma `sha256(chave + mensagem)`. Pela construção de Merkle-Damgård, quem conhece esse hash e o tamanho da mensagem consegue calcular o hash da mensagem com mais dados no final, sem saber a chave (ataque de extensão de comprimento). Para isso existe o HMAC.

O SHA-256 também não serve sozinho para guardar senhas, que é um dos problemas do SecureDocs ("as senhas são mantidas diretamente no banco de dados"). Ele é rápido de propósito, e isso facilita testar bilhões de senhas por segundo. Para senhas o certo é uma função lenta e com sal, como Argon2, bcrypt ou PBKDF2.

## Conclusão

O SHA-256 resolve a parte de integridade do SecureDocs: qualquer alteração em um documento, até de um único bit, muda em média metade dos bits do hash e é detectada na comparação. Nos testes, o contrato com o valor alterado de R$ 100.000,00 para R$ 900.000,00, que é exatamente o caso relatado pelo cliente, foi recusado.

A implementação segue o FIPS 180-4, bate com os vetores oficiais do NIST e com o `hashlib` em todos os testes, e tem a mesma entrada e saída do `hashlib.sha256`. Por isso ela entra direto no lugar do `hashlib` nas assinaturas: com ela, o DSA continua gerando assinaturas que o OpenSSL aceita.

O hash sozinho não diz quem enviou o documento, porque qualquer um pode recalcular. Juntando o hash com a assinatura digital, o SecureDocs passa a garantir integridade, autenticidade e não repúdio, que é a resposta à pergunta da missão.

## Referências

- NIST. FIPS 180-4: Secure Hash Standard (SHS). Gaithersburg, 2015.
- NIST. FIPS 202: SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions. Gaithersburg, 2015.
- NIST. Cryptographic Standards and Guidelines: Examples with Intermediate Values (SHA-256).
- Merkle, R. One Way Hash Functions and DES. CRYPTO 1989.
- Damgård, I. A Design Principle for Hash Functions. CRYPTO 1989.
- Wang, X.; Yu, H. How to Break MD5 and Other Hash Functions. EUROCRYPT 2005.
- Stevens, M. et al. The First Collision for Full SHA-1. CRYPTO 2017.
- Stallings, W. Criptografia e segurança de redes: princípios e práticas. 6. ed. São Paulo: Pearson, 2015.
- Menezes, A.; van Oorschot, P.; Vanstone, S. Handbook of Applied Cryptography. CRC Press, 1996.
- Python Software Foundation. Documentação do módulo `hashlib`.

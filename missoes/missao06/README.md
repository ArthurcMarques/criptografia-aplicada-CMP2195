# DSA - SecureDocs (Missão 6)

Implementação do DSA (Digital Signature Algorithm) em Python, feita para a missão 6 do SecureDocs: "Quem realmente enviou o contrato?".

Na missão 5 o SecureDocs passou a verificar a integridade dos documentos com hash. Só que o hash sozinho não resolve o problema do cliente que recebeu um contrato diferente do original: quem altera o contrato pode simplesmente calcular o hash de novo. Para provar quem enviou o documento, precisamos de algo que dependa de uma chave que só o remetente tem. É isso que a assinatura digital faz.

Não usamos nenhuma biblioteca de criptografia na implementação. Só `hashlib` para o SHA-256 e `secrets` para os números aleatórios, as duas já vêm com o Python. A biblioteca `cryptography` aparece apenas no arquivo de testes, para conferir se o nosso resultado bate com o do OpenSSL.

## Arquivos

`dsa.py` tem todas as funções. Se rodar ele direto, abre um menu para gerar chaves, assinar e verificar.

`testes.py` testa as funções com `assert`.

## Como rodar

Precisa de Python 3.8 ou mais novo (por causa do `pow(k, -1, q)` para o inverso modular).

```
python dsa.py
python testes.py
```

O `testes.py` precisa da biblioteca `cryptography` instalada (`pip install cryptography`). O `dsa.py` não precisa de nada.

A geração dos parâmetros demora alguns segundos, porque precisa achar um primo de 2048 bits.

## Menu

O `dsa.py` abre um menu com cinco opções: gerar chaves, assinar, verificar, demonstração e sair.

Os arquivos são digitados pelo nome ou caminho (por exemplo `contrato.pdf` ou `C:\docs\contrato.pdf`). Quando aparece um nome entre colchetes, como `[contrato.pdf.alice.assinatura]`, é só apertar Enter para usar ele.

Gerar chaves pede o nome do dono (por exemplo `alice`) e salva `alice_priv.txt` e `alice_pub.txt`. A chave privada fica só com quem assina; a pública pode ser enviada para qualquer um. Se já existirem chaves com esse nome, o programa avisa e só apaga se você confirmar. Com nomes diferentes nada é apagado, cada pessoa tem seus próprios arquivos.

Ao assinar, o programa pergunta quem vai assinar e usa a chave privada dessa pessoa. Ao verificar, pergunta quem deveria ter assinado e usa a chave pública dela.

Para assinar ou verificar, dá para digitar o texto na hora ou informar um arquivo de qualquer tipo (PDF, Word, imagem). A assinatura de um arquivo é salva por padrão como `contrato.pdf.alice.assinatura`, e a de um texto digitado como `assinatura_alice.txt`. Para verificar um texto digitado, ele precisa ser igual ao assinado, inclusive espaços e acentos.

As chaves e as assinaturas são arquivos de texto com um número em hexadecimal por linha. A chave privada guarda p, q, g e x; a pública guarda p, q, g e y; a assinatura guarda r e s.

Ao assinar, o programa mostra os dois números da assinatura e o que cada um é (explicado na seção "A fórmula de s e o papel do k").

A demonstração (opção 4) cria uma Alice e uma Eva, assina um contrato e mostra quatro verificações: o contrato original é aceito, e são recusados o contrato com o valor alterado, a verificação com a chave da Eva e a Eva assinando no lugar da Alice. No final ela roda o ataque do k repetido.

## Exemplo de uso no código

```python
from dsa import *

p, q, g = gerar_parametros()
x, y = gerar_chaves(p, q, g)   # x é a chave privada, y a pública

contrato = open("contrato.pdf", "rb").read()
assinatura = assinar(contrato, x, p, q, g)

verificar(contrato, assinatura, y, p, q, g)   # True
```

Se mudar um byte do contrato, ou usar o `y` de outra pessoa, `verificar` retorna `False`.

## Funções

| Função | O que faz |
|---|---|
| `eh_primo(n)` | teste de Miller-Rabin |
| `primo_aleatorio(bits)` | sorteia um primo com o tamanho pedido |
| `gerar_parametros(L, N)` | gera p, q e g (padrão: 2048 e 256 bits) |
| `gerar_chaves(p, q, g)` | devolve a chave privada x e a pública y |
| `hash_msg(msg, q)` | SHA-256 da mensagem como número |
| `assinar(msg, x, p, q, g)` | devolve a assinatura (r, s) |
| `verificar(msg, assinatura, y, p, q, g)` | True ou False |
| `ataque_k_repetido(...)` | recupera x a partir de duas assinaturas com o mesmo k |
| `salvar_numeros(nome, numeros)` | grava chaves ou assinatura em arquivo |
| `ler_numeros(nome)` | lê de volta o que foi gravado |

As outras funções (`pedir_nome`, `pedir_arquivo`, `pedir_mensagem`, `mostrar_assinatura` e as `menu_...`) são só do menu.

O hash é calculado só dentro de `hash_msg`. Hoje ela usa o `hashlib.sha256`, que recebe `bytes` e devolve 32 bytes (256 bits); depois o resultado vira um número inteiro. Essa linha vai ser trocada pela função de hash feita pelo Henrique, que precisa ter a mesma entrada e saída.

## Referencial teórico

### Integridade, autenticidade e não repúdio

Integridade é a garantia de que o documento não foi modificado. Ela vem do hash: qualquer alteração no documento muda o resumo e a assinatura deixa de valer.

Autenticidade é a garantia de quem é o autor. Só quem tem a chave privada consegue produzir uma assinatura que a chave pública correspondente aceite.

Não repúdio quer dizer que quem assinou não pode negar depois, porque só ele tem a chave privada. Isso é diferente de um MAC (como o HMAC), em que as duas partes usam a mesma chave e qualquer uma delas poderia ter gerado o código.

### Criptografia assimétrica aplicada à assinatura

Na assinatura digital as chaves trocam de papel em relação à cifragem: o remetente usa a chave privada para assinar, e qualquer pessoa usa a chave pública para verificar. O fluxo pedido na missão é:

```
Assinatura:  Documento -> Hash -> Assinatura com chave privada -> (r, s)
Verificação: Documento + Assinatura + Chave pública -> válida ou inválida
```

Assina-se o hash e não o documento inteiro porque o hash tem tamanho fixo (256 bits). Assim a conta custa o mesmo para um arquivo de 1 KB ou de 1 GB.

### O problema do logaritmo discreto

A segurança do DSA vem do problema do logaritmo discreto. Dados um primo p, um gerador g e um valor y = g^x mod p, não existe forma conhecida de descobrir x em tempo viável quando p é grande (2048 bits ou mais). O DSA é uma variante dos esquemas de ElGamal e de Schnorr que trabalha num subgrupo de ordem prima q. Por isso as assinaturas são curtas, dois números de 256 bits.

### Histórico e situação atual

O DSA foi proposto pelo NIST em 1991 e publicado no FIPS 186 em 1994. A versão FIPS 186-4, de 2013, define os tamanhos usados aqui. Na revisão FIPS 186-5, de 2023, o NIST deixou de aprovar o DSA para gerar assinaturas novas e manteve ele só para verificar assinaturas antigas. A recomendação passou a ser ECDSA, EdDSA ou RSA. Mesmo assim o DSA é uma boa base para estudo, porque o ECDSA funciona quase igual, trocando as contas módulo p por contas numa curva elíptica.

### A fórmula de s e o papel do k

A segunda parte da assinatura é:

```
s = k^-1 * (z + x*r) mod q
```

Cada termo tem uma função. O z é o hash do documento, então s muda se o documento mudar (integridade). O x é a chave privada, então só quem tem x chega nesse valor de s (autenticidade e não repúdio). O r = (g^k mod p) mod q prende s ao mesmo k usado na primeira parte da assinatura.

O k^-1 é o que esconde a chave privada. Quem vê a assinatura conhece s, r e z, mas a equação tem duas incógnitas, k e x, e com uma equação só não dá para isolar x. Também não dá para tirar k de r, porque isso seria resolver o logaritmo discreto. O verificador não precisa de k nem de x: ele usa a chave pública y para conferir se a conta fecha.

Isso só vale enquanto k for secreto e nunca se repetir. Se o atacante souber o k de uma única assinatura, a equação fica com uma incógnita só e a chave sai direto:

```
x = (s*k - z) * r^-1 mod q
```

Se k for reutilizado em dois documentos diferentes, o atacante nem precisa conhecer k. Como r depende só de k, as duas assinaturas têm o mesmo r, e ele fica com duas equações:

```
s1 = k^-1 * (z1 + x*r) mod q
s2 = k^-1 * (z2 + x*r) mod q
```

Multiplicando as duas por k e subtraindo uma da outra, o termo x*r desaparece:

```
k*(s1 - s2) = z1 - z2   ->   k = (z1 - z2) * (s1 - s2)^-1 mod q
```

Com k em mãos, a fórmula anterior devolve x. São duas equações e duas incógnitas, e o sistema tem solução. Por isso o FIPS 186-4 exige um k novo, secreto e imprevisível em cada assinatura. Mesmo um k só parcialmente previsível já permite recuperar a chave com técnicas mais elaboradas.

## Descrição do algoritmo

### Parâmetros (públicos)

1. Escolher um primo q de N bits (N = 256).
2. Escolher um primo p de L bits (L = 2048) tal que q divide p - 1.
3. Calcular g = h^((p-1)/q) mod p, começando com h = 2 e aumentando até g ser maior que 1. Assim g tem ordem q.

Os pares (L, N) aceitos pelo FIPS 186-4 são (1024, 160), (2048, 224), (2048, 256) e (3072, 256). Os parâmetros podem ser os mesmos para todos os usuários.

No código, p é encontrado sorteando m até que p = q*m + 1 seja primo e tenha 2048 bits. O FIPS 186-4 (apêndice A.1.1.2) usa um método com hash para isso; o nosso é mais simples, mas o resultado tem a mesma estrutura.

### Geração das chaves

1. Chave privada: x aleatório, com 0 < x < q.
2. Chave pública: y = g^x mod p.

### Assinatura

1. Calcular z, o SHA-256 do documento como número (se q tivesse menos de 256 bits, pegaríamos só os bits da esquerda).
2. Sortear k com 0 < k < q, novo a cada assinatura.
3. r = (g^k mod p) mod q. Se r der 0, sortear outro k.
4. s = k^-1 * (z + x*r) mod q. Se s der 0, sortear outro k.
5. A assinatura é o par (r, s).

### Verificação

1. Recusar se r ou s estiverem fora do intervalo entre 0 e q (exclusive).
2. w = s^-1 mod q
3. u1 = z*w mod q e u2 = r*w mod q
4. v = (g^u1 * y^u2 mod p) mod q
5. A assinatura vale se, e somente se, v = r.

### Por que a verificação funciona

Da fórmula de s sai que k = s^-1 * (z + x*r) = w*z + w*x*r (mod q). Então:

```
g^u1 * y^u2 = g^(w*z) * g^(x*w*r) = g^(w*z + x*w*r) = g^k   (mod p)
```

Logo v = (g^k mod p) mod q = r. Se o documento for alterado, z muda e a igualdade deixa de valer. Se a chave pública for de outra pessoa, y não corresponde ao x usado.

### Exemplo com números pequenos

Só para entender as contas (números desse tamanho não têm segurança nenhuma).

Parâmetros: p = 23 e q = 11 (11 divide 22). Com h = 2, g = 2^2 mod 23 = 4. Chave privada x = 3, então y = 4^3 mod 23 = 18. Vamos fingir que o hash do documento deu z = 7.

Assinatura com k = 5:

```
r = (4^5 mod 23) mod 11 = 12 mod 11 = 1
k^-1 mod 11 = 9            (porque 5*9 = 45 = 4*11 + 1)
s = 9 * (7 + 3*1) mod 11 = 90 mod 11 = 2
```

A assinatura é (1, 2). Verificação:

```
w  = 2^-1 mod 11 = 6
u1 = 7*6 mod 11 = 9
u2 = 1*6 mod 11 = 6
v  = (4^9 * 18^6 mod 23) mod 11 = (13 * 8 mod 23) mod 11 = 12 mod 11 = 1
```

v = 1 = r, então a assinatura é válida.

## Testes

O `testes.py` confere:

- se p tem 2048 bits, q tem 256 bits, q divide p - 1 e g tem ordem q;
- se uma assinatura correta é aceita;
- se ela é recusada quando o documento muda, quando r ou s são alterados e quando a chave pública é de outra pessoa;
- se o ataque do k repetido recupera a chave privada;
- se uma assinatura nossa é aceita pela biblioteca `cryptography` e uma dela é aceita pelo nosso código;
- se chaves e assinatura continuam funcionando depois de salvas em arquivo e lidas de volta (os arquivos de teste são apagados no final).

Se tudo der certo, aparece `todos os testes passaram`. O teste com a `cryptography` mostra que a implementação segue o padrão: as nossas assinaturas são aceitas pelo OpenSSL e as dele pelo nosso código. O menu não entra nos testes porque depende de alguém digitando; ele foi testado rodando o programa.

## O ataque do k repetido na prática

A função `ataque_k_repetido` aplica as fórmulas da seção "A fórmula de s e o papel do k": recebe duas mensagens assinadas com o mesmo k e devolve a chave privada x. O `dsa.py` mostra o ataque funcionando no final da demonstração, e o `testes.py` confere que a chave recuperada é a certa.

Esse erro aconteceu de verdade: em 2010 ele permitiu extrair a chave de assinatura do PlayStation 3, que usava ECDSA (o mesmo problema vale para ele).

Por isso o parâmetro `k` da função `assinar` existe só para o teste. No uso normal ele fica `None` e o k é sorteado com `secrets`, que usa o gerador aleatório seguro do sistema operacional. O módulo `random` não serve para isso, porque os números dele podem ser previstos. Outra defesa é o k determinístico da RFC 6979, que calcula k a partir da chave privada e do hash da mensagem e não depende de um bom gerador aleatório.

## Limitações

O código é para estudo. Ele não protege contra ataques de tempo (timing) e não foi revisado por ninguém de fora do grupo. Num sistema real o certo é usar uma biblioteca pronta, como a `cryptography`.

O DSA garante que a assinatura foi feita com aquela chave privada, mas não garante de quem é a chave pública. Se a Eva entregar a chave pública dela dizendo que é da Alice, o sistema aceita. Para resolver isso é preciso certificado digital e uma infraestrutura de chaves públicas.

E como dito no histórico, o NIST não aprova mais o DSA para assinaturas novas.

## Conclusão

Com o DSA o SecureDocs consegue responder à pergunta da missão. Juntando o hash SHA-256 com uma assinatura feita com a chave privada, o sistema passa a garantir integridade, porque qualquer alteração invalida a assinatura; autenticidade, porque só a chave privada certa gera uma assinatura aceita; e não repúdio, porque quem assinou não pode negar. Nos testes, o contrato com o valor alterado foi recusado, que é exatamente o caso relatado pelo cliente.

Os limites também ficaram claros: tudo depende do k ser secreto e nunca repetido, a assinatura não diz quem é o dono da chave pública, e o DSA está saindo de uso. Para a versão final do SecureDocs a recomendação é ECDSA ou Ed25519 usando uma biblioteca auditada. Os conceitos que implementamos aqui são os mesmos.

## Referências

- NIST. FIPS 186-4: Digital Signature Standard (DSS). Gaithersburg, 2013.
- NIST. FIPS 186-5: Digital Signature Standard (DSS). Gaithersburg, 2023.
- Pornin, T. RFC 6979: Deterministic Usage of the Digital Signature Algorithm (DSA) and Elliptic Curve Digital Signature Algorithm (ECDSA). IETF, 2013.
- Stallings, W. Criptografia e segurança de redes: princípios e práticas. 6. ed. São Paulo: Pearson, 2015.
- Menezes, A.; van Oorschot, P.; Vanstone, S. Handbook of Applied Cryptography. CRC Press, 1996.
- Python Software Foundation. Documentação do módulo `secrets`.
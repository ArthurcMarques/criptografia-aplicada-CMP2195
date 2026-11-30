
# SecureDocs — Assinaturas Digitais e Integridade

**Disciplina:** Criptografia Aplicada — CMP2195
**Instituição:** Pontifícia Universidade Católica de Goiás (PUC Goiás)
**Atividade:** Quarta missão — Projeto final
**Tema sorteado:** Missão 06 — SecureDocs

## 1. Sobre o projeto

O SecureDocs é uma biblioteca criptográfica educacional desenvolvida em Python, destinada à geração e à verificação de assinaturas digitais e à validação da integridade de documentos.

O projeto reúne três algoritmos criptográficos implementados pelos integrantes do grupo: RSA, DSA e SHA-256. As implementações foram integradas em uma interface única de linha de comando, permitindo a utilização individual dos algoritmos e a demonstração de seu funcionamento conjunto.

## 2. Algoritmos implementados

### RSA — Rivest, Shamir e Adleman

Algoritmo de criptografia assimétrica utilizado neste projeto para assinaturas digitais.

Funcionalidades:

- Geração de chaves pública e privada.
- Geração de assinaturas digitais de arquivos.
- Verificação de assinaturas digitais.
- Utilização do SHA-256 no processo de assinatura.
- Detecção de alterações no documento assinado.

### DSA — Digital Signature Algorithm

Algoritmo assimétrico desenvolvido especificamente para assinaturas digitais.

Funcionalidades:

- Geração de parâmetros criptográficos.
- Geração e armazenamento de chaves.
- Assinatura de textos e arquivos.
- Verificação de assinaturas digitais.
- Demonstração de adulteração de documentos.
- Demonstração dos riscos associados à reutilização do parâmetro k.

### SHA-256 — Secure Hash Algorithm

Função hash criptográfica que produz um resumo de 256 bits, independentemente do tamanho da entrada.

Funcionalidades:

- Geração de hashes de textos e arquivos.
- Armazenamento de hashes.
- Verificação de integridade de documentos.
- Demonstração do efeito avalanche.
- Visualização das etapas internas do algoritmo e de suas 64 rodadas.
- Comparação dos resultados com a biblioteca hashlib do Python.

## 3. Estrutura do projeto

| Arquivo                  | Descrição                                               |
| ------------------------ | --------------------------------------------------------- |
| `main.py`              | Menu principal e demonstração integrada                 |
| `rsa_assinatura.py`    | Implementação do RSA para assinaturas digitais          |
| `dsa.py`               | Implementação do DSA                                    |
| `sha256.py`            | Implementação da função hash SHA-256                  |
| `integridade.py`       | Verificação de integridade e demonstrações do SHA-256 |
| `testes.py`            | Testes individuais do DSA                                 |
| `testes_sha256.py`     | Testes individuais do SHA-256                             |
| `testes_integrados.py` | Testes de integração dos algoritmos                     |
| `contrato.txt`         | Documento de exemplo                                      |
| `README_DSA.md`        | Documentação específica do DSA                         |
| `README_SHA256.md`     | Documentação específica do SHA-256                     |

## 4. Como executar

É necessário possuir o Python 3 instalado.

A partir da raiz do repositório, acesse o diretório da missão:

```bash
cd missoes/missao04
```

Execute o programa principal:

```bash
python main.py
```

O seguinte menu será apresentado:

```text
=== SecureDocs | Missão 6 ===
1 - RSA
2 - DSA
3 - SHA-256 e integridade
4 - Demonstração integrada
0 - Sair
```

## 5. Testes integrados

Para executar os testes automatizados de integração:

```bash
python testes_integrados.py
```

Também é possível selecionar a opção 4 do menu principal para realizar uma demonstração prática dos três algoritmos.

## 6. Resultados experimentais

Durante os testes, foram obtidos os seguintes resultados:

| Experimento                                            | Resultado                                   |
| ------------------------------------------------------ | ------------------------------------------- |
| Verificação RSA do documento original                | Válida                                     |
| Verificação RSA do documento alterado                | Inválida                                   |
| Verificação DSA do documento original                | Válida                                     |
| Verificação DSA do documento alterado                | Inválida                                   |
| Verificação DSA com chave pública incorreta         | Inválida                                   |
| Comparação do SHA-256 implementado com hashlib       | Resultados idênticos nas entradas testadas |
| Detecção de adulteração pelo SHA-256               | Bem-sucedida                                |
| Demonstração do ataque de reutilização de k no DSA | Bem-sucedida                                |

No experimento do efeito avalanche, foram realizadas alterações individuais nos 328 bits de um documento de exemplo. Observou-se uma alteração média de 128,3 dos 256 bits do hash, correspondente a aproximadamente 50,1%.

Esse resultado demonstra experimentalmente a sensibilidade do SHA-256 a pequenas alterações na entrada.

## 7. Divisão das responsabilidades

| Integrante | Responsabilidade                                                                                      |
| ---------- | ----------------------------------------------------------------------------------------------------- |
| Dylan      | Implementação do RSA                                                                                |
| Arthur     | Implementação do DSA                                                                                |
| Henrique   | Implementação do SHA-256 e verificação de integridade                                             |
| Myllena    | Integração dos algoritmos, interface principal, testes integrados e organização da documentação |

## 8. Considerações finais

O desenvolvimento do SecureDocs permitiu aplicar conceitos fundamentais da criptografia assimétrica, das assinaturas digitais e das funções hash criptográficas.

A integração dos algoritmos possibilitou demonstrar, na prática, mecanismos de autenticidade e integridade de documentos digitais.

## 9. Aviso

Este projeto foi desenvolvido exclusivamente para fins acadêmicos e educacionais. As implementações não foram submetidas a auditorias de segurança e não são recomendadas para utilização em ambientes de produção.

O DSA é apresentado para fins de estudo, não como recomendação para novos sistemas de assinatura digital.

As chaves privadas geradas durante os testes não devem ser compartilhadas ou publicadas no repositório.

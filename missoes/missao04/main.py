"""Menu integrado da Missão 6 — uso acadêmico."""
import subprocess
import sys
from pathlib import Path
import rsa_assinatura as rsa
import dsa
from sha256 import sha256

BASE = Path(__file__).resolve().parent

def demonstracao():
    msg = b'Contrato TechSecure - valor R$ 100.000,00'
    alterado = msg.replace(b'100.000', b'900.000')
    print('SHA-256 original:', sha256(msg).hexdigest())
    print('SHA-256 alterado:', sha256(alterado).hexdigest())
    print('Gerando chaves RSA...')
    pub, priv = rsa.gerar_chaves(2048, 65537)
    assinatura = rsa.assinar(msg, priv)
    print('RSA original:', rsa.verificar(msg, assinatura, pub))
    print('RSA alterado:', rsa.verificar(alterado, assinatura, pub))
    print('Gerando parâmetros DSA...')
    p, q, g = dsa.gerar_parametros()
    x, y = dsa.gerar_chaves(p, q, g)
    assinatura = dsa.assinar(msg, x, p, q, g)
    print('DSA original:', dsa.verificar(msg, assinatura, y, p, q, g))
    print('DSA alterado:', dsa.verificar(alterado, assinatura, y, p, q, g))

def menu_rsa():
    pub = priv = None
    while True:
        op = input('\n1 - Gerar chaves RSA (sessão)\n2 - Assinar arquivo\n3 - Verificar arquivo\n0 - Voltar\n> ')
        if op == '0': return
        if op == '1':
            pub, priv = rsa.gerar_chaves(2048, 65537)
            print('Chaves geradas. Permanecem na memória durante este submenu.')
        elif op in ('2','3'):
            if pub is None:
                print('Gere as chaves primeiro.'); continue
            arquivo = Path(input('Documento: ').strip().strip('"'))
            sig = Path(input('Arquivo de assinatura: ').strip().strip('"'))
            if op == '2':
                if arquivo.resolve() == sig.resolve(): raise ValueError('Use caminhos diferentes')
                with sig.open('xb') as f: f.write(rsa.assinar(arquivo.read_bytes(), priv))
                print('Assinatura salva.')
            else: print('Válida' if rsa.verificar(arquivo.read_bytes(), sig.read_bytes(), pub) else 'Inválida')

def main():
    while True:
        print('\n=== SecureDocs | Missão 6 ===\n1 - RSA\n2 - DSA\n3 - SHA-256 e integridade\n4 - Demonstração integrada\n0 - Sair')
        op = input('> ').strip()
        try:
            if op == '0': return
            if op == '1': menu_rsa()
            elif op in ('2','3'): subprocess.run([sys.executable, str(BASE/('dsa.py' if op=='2' else 'integridade.py'))], check=True)
            elif op == '4': demonstracao()
            else: print('Opção inválida.')
        except (OSError, ValueError, subprocess.CalledProcessError) as e: print('Erro:', e)
if __name__ == '__main__': main()

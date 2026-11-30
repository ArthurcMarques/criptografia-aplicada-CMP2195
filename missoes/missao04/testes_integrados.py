import hashlib
import rsa_assinatura as rsa
import dsa
from sha256 import sha256

def main():
    msg = b'Contrato TechSecure - valor R$ 100.000,00'
    alt = msg.replace(b'100.000', b'900.000')
    assert sha256(msg).digest() == hashlib.sha256(msg).digest()
    assert sha256(msg).digest() != sha256(alt).digest()
    pub, priv = rsa.gerar_chaves(2048,65537)
    assert pub[0].bit_length() == 2048
    sig = rsa.assinar(msg,priv)
    assert rsa.verificar(msg,sig,pub)
    assert not rsa.verificar(alt,sig,pub)
    assert not rsa.verificar(msg,b'\x00'+sig,pub)
    assert not rsa.verificar(msg,rsa.inverter_um_bit(sig),pub)
    pub2,_ = rsa.gerar_chaves(2048,65537)
    assert not rsa.verificar(msg,sig,pub2)
    print('RSA + SHA-256: OK')
    p,q,g = dsa.gerar_parametros()
    x,y = dsa.gerar_chaves(p,q,g)
    sig = dsa.assinar(msg,x,p,q,g)
    assert dsa.verificar(msg,sig,y,p,q,g)
    assert not dsa.verificar(alt,sig,y,p,q,g)
    assert not dsa.verificar(msg,(sig[0],0),y,p,q,g)
    _,y2 = dsa.gerar_chaves(p,q,g)
    assert not dsa.verificar(msg,sig,y2,p,q,g)
    print('DSA + SHA-256: OK')
if __name__ == '__main__': main()

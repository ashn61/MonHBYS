import bcrypt

def sifre_hashle(sifre: str) -> str:
    """Düz metin şifreyi bcrypt ile hash'ler."""
    salt = bcrypt.gensalt()
    hash_bytes = bcrypt.hashpw(sifre.encode('utf-8'), salt)
    return hash_bytes.decode('utf-8')

def sifre_dogrula(duz_sifre: str, hashli_sifre: str) -> bool:
    """Verilen şifrenin hash ile eşleşip eşleşmediğini kontrol eder."""
    try:
        return bcrypt.checkpw(
            duz_sifre.encode('utf-8'),
            hashli_sifre.encode('utf-8')
        )
    except Exception:
        return False

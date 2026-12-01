"""Argon2id (RNF-05)."""
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

_ph = PasswordHasher()  # parámetros recomendados por argon2-cffi (RFC 9106)


class HasherArgon2:
    def hash(self, password: str) -> str:
        return _ph.hash(password)

    def verificar(self, hash_: str, password: str) -> bool:
        try:
            return _ph.verify(hash_, password)
        except (VerifyMismatchError, InvalidHashError):
            return False

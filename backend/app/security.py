from pwdlib import PasswordHash

# Argon2 with the library's recommended settings.
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)

from pwdlib import PasswordHash


class PasswordHasher:
    """Hash de contraseñas con Argon2 (nunca se guarda la contraseña en texto plano)."""

    def __init__(self):
        self._hasher = PasswordHash.recommended()
        # Hash de una contraseña cualquiera: se usa para que un login con email inexistente
        # tarde lo mismo que uno con contraseña incorrecta (no revela qué emails existen).
        self._hashFicticio = self._hasher.hash("contraseña-ficticia")

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verificar(self, password: str, passwordHash: str | None) -> bool:
        if not passwordHash:
            self._hasher.verify(password, self._hashFicticio)
            return False
        return self._hasher.verify(password, passwordHash)

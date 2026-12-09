from datetime import datetime, timedelta, timezone

import jwt

from entities.Usuario import Usuario
from exceptions.DomainException import NoAutenticadoException


class TokenService:
    def __init__(self, secret: str, algoritmo: str, expiraMinutos: int):
        self.secret = secret
        self.algoritmo = algoritmo
        self.expiraMinutos = expiraMinutos

    def generar(self, usuario: Usuario) -> str:
        ahora = datetime.now(timezone.utc)
        payload = {
            "sub": str(usuario.id),
            "rol": usuario.rol.value,
            "iat": ahora,
            "exp": ahora + timedelta(minutes=self.expiraMinutos),
        }
        return jwt.encode(payload, self.secret, algorithm=self.algoritmo)

    def obtenerUsuarioId(self, token: str) -> int:
        """Valida firma y vencimiento y devuelve el id del usuario."""
        try:
            payload = jwt.decode(token, self.secret, algorithms=[self.algoritmo],
                                 options={"require": ["sub", "exp"]})
            return int(payload["sub"])
        except jwt.ExpiredSignatureError:
            raise NoAutenticadoException("El token está vencido")
        except (jwt.InvalidTokenError, ValueError):
            raise NoAutenticadoException("Token inválido")

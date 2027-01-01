from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from basedatos import obtener_sesion
from modelos import Bibliotecario

# DEUDA DECLARADA: la clave de firma está escrita en el código. Se mueve a un .env en el Sprint 7.
CLAVE_SECRETA = "cambia-esta-clave-antes-de-usarla-en-serio"
ALGORITMO = "HS256"
MINUTOS_DE_VIGENCIA = 1

esquema_oauth2 = OAuth2PasswordBearer(tokenUrl="login")


def hashear(contrasena: str) -> str:
    return bcrypt.hashpw(contrasena.encode(), bcrypt.gensalt()).decode()


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    try:
        return bcrypt.checkpw(contrasena.encode(), hash_guardado.encode())
    except ValueError:
        # bcrypt no acepta contraseñas de más de 72 bytes: esa no puede ser la correcta.
        return False


def crear_token(correo: str) -> str:
    vence = datetime.now(timezone.utc) + timedelta(minutes=MINUTOS_DE_VIGENCIA)
    return jwt.encode({"sub": correo, "exp": vence}, CLAVE_SECRETA, algorithm=ALGORITMO)


# Dependencia que protege los endpoints que escriben: abre el token del header Authorization.
# Lanza 401 si el token está alterado o vencido (un solo except JWTError atrapa los dos),
# o si el correo que trae ya no es de ningún bibliotecario.
def bibliotecario_actual(
    token: str = Depends(esquema_oauth2),
    sesion: Session = Depends(obtener_sesion),
) -> Bibliotecario:
    try:
        contenido = jwt.decode(token, CLAVE_SECRETA, algorithms=[ALGORITMO])
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o vencido")
    bibliotecario = sesion.query(Bibliotecario).filter_by(correo=contenido["sub"]).first()
    if bibliotecario is None:
        raise HTTPException(status_code=401, detail="Token inválido o vencido")
    return bibliotecario
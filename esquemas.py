from pydantic import BaseModel, ConfigDict, Field, field_validator


class LibroCrear(BaseModel):
    nombre: str = Field(min_length=2, max_length=200)
    autor_id: int = Field(ge=1, le=9999)
    editorial_id: int = Field(ge=1, le=9999)

    @field_validator("nombre")
    @classmethod
    def titulo_sin_gritos(cls, valor: str) -> str:
        if valor.isupper():
            raise ValueError("el título no se escribe todo en mayúsculas")
        return valor


class LibroActualizar(LibroCrear):
    pass


class LibroLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    autor_id: int
    editorial_id: int



class UsuarioCrear(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    edad: int = Field(ge=0, le=120)
    direccion: str = Field(min_length=5, max_length=200)

    @field_validator("nombre")
    @classmethod
    def trae_nombre_y_apellido(cls, valor: str) -> str:
        if len(valor.split()) < 2:
            raise ValueError("el nombre tiene que traer nombre y apellido, separados por un espacio")
        return valor


class UsuarioLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    edad: int
    direccion: str


class AutorCrear(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)


class AutorLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class EditorialCrear(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)


class EditorialLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
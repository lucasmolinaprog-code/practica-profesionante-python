from fastapi import FastAPI, Query, Path, Body, HTTPException
from pydantic import BaseModel, Field
from typing import Annotated


app = FastAPI()

app.title="VideoJuegos"


not_found = {
    404: {
        "description":"No se encontró el videojuego con ese ID",
        "content": {
            "application/json": {
                "example": {
                    "detail": "Video juego no encontrado",
                }
            }
        },
    },
}

TITULO_MIN_MAX = Annotated[str,Field(min_length=2,max_length=30,description="Titulo del VideoJuego")]
ANIO_LANZAMIENTO =Annotated[int,Field(ge=1700,le=2030,description="Año de lanzamiento")]
GANERO=Annotated[str,Field(min_length=3,max_length=30,description="Genero del videojuego")]
BOLL_ACTIVO = Annotated[bool,Field(description="Disponible?")]

class VideojuegoSchema(BaseModel):
    id:Annotated[int,Field(gt=0,description="Id del Video Juego")]
    titulo: TITULO_MIN_MAX
    Anio: ANIO_LANZAMIENTO
    genero: GANERO
    activo: BOLL_ACTIVO = True


class VideojuegoInputSchema(BaseModel):
    titulo: TITULO_MIN_MAX
    año : ANIO_LANZAMIENTO
    genero : GANERO
    activo : BOLL_ACTIVO = True




videojuegos = [
    {"id": 1, "titulo": "Diablo 3", "año": 2012, "genero": "RPG", "activo": True},
    {"id": 2, "titulo": "CS2", "año": 2023, "genero": "shooter", "activo": True},
    {"id": 3, "titulo": "Minecraft", "año": 2011, "genero": "sandbox", "activo": True},
]


@app.get("/videojuego",response_model=list[VideojuegoSchema])
async def get_filtrar_videoJuegos(
    genero:  Annotated[str | None, Query(description="Filtrar por género", max_length=30)] = None,
    ordenar: Annotated[str | None, Query(description="Ordenar por 'titulo' o 'año'")] = None,
):
    resultado = list(videojuegos)
    if genero:
        resultado = [j for j in resultado if j["genero"].lower() == genero.lower()]

    if ordenar == "titulo":
        resultado = sorted(resultado, key=lambda x: x["titulo"])
    elif ordenar == "año":
        resultado = sorted(resultado, key=lambda x: x["año"])

    return resultado

@app.get("/videojuego/{id}", 
response_model=VideojuegoSchema,
responses=not_found)
async def get_videojuego_by_id(
    id: Annotated[int, Path(gt=0, description="ID del videojuego (mayor a 0)")],
):
    for juego in videojuegos:
        if juego["id"] == id:
            return juego
    raise HTTPException(status_code=404, detail="Videojuego no encontrado")



@app.post("/videojuego", response_model=list[VideojuegoSchema])
async def agregar_videojuego(nuevo: VideojuegoInputSchema):
    id_nuevo= max(j["id"] for j in videojuegos) + 1
    juego = {"id": id_nuevo, **nuevo.model_dump()}
    videojuegos.append(juego)
    return videojuegos


@app.put("/videojuego/{id}", response_model=VideojuegoSchema, responses=not_found)
async def modificar_videojuego(
    id:    Annotated[int, Path(gt=0, description="ID del videojuego (mayor a 0)")],
    datos: VideojuegoInputSchema,
):
    for juego in videojuegos:
        if juego["id"] == id:
            juego["titulo"] = datos.titulo
            juego["año"]    = datos.anio
            juego["genero"] = datos.genero
            juego["activo"] = datos.activo
            return juego
    raise HTTPException(status_code=404, detail="Videojuego no encontrado")

@app.delete("/videojuego/{id}", response_model=VideojuegoSchema, responses=not_found)
async def borrar_videojuego(
    id:     Annotated[int,  Path(gt=0, description="ID del videojuego (mayor a 0)")],
    logico: Annotated[bool, Query(description="True = borrado lógico | False = borrado físico")] = True,
):
    for juego in videojuegos:
        if juego["id"] == id:
            if logico:
                juego["activo"] = False
            else:
                videojuegos.remove(juego)
            return juego
    raise HTTPException(status_code=404, detail="Videojuego no encontrado")
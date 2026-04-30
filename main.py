from fastapi import FastAPI, Query, Path, Body

app = FastAPI()

videojuegos = [
    {"id": 1, "titulo": "Diablo 3", "año": 2012, "genero": "RPG", "activo": True},
    {"id": 2, "titulo": "CS2", "año": 2023, "genero": "shooter", "activo": True},
    {"id": 3, "titulo": "Minecraft", "año": 2011, "genero": "sandbox", "activo": True},
]

@app.get("/videojuego")
async def filtrar_genero(
    genero: str = Query(description="¿Por qué género desea filtrar?", default=None),
    ordenar: str = Query(description="¿Desea ordenar por año o título?", default=None)
):
    juegos_filtrados = videojuegos
    if genero:
        juegos_filtrados = [
            j for j in videojuegos
            if j["genero"].lower() == genero.lower()
        ]
    if ordenar:
        if ordenar == "titulo":
            juegos_filtrados = sorted(juegos_filtrados, key=lambda x: x["titulo"])
        elif ordenar == "año":
            juegos_filtrados = sorted(juegos_filtrados, key=lambda x: x["año"])
    return juegos_filtrados if juegos_filtrados else {"detail": "no encontrado"}

@app.get("/videojuego/{id}")
async def videojuego_id(
    id: int = Path(gt=0, description="ID mayor a 0")
):
    resultado = [j for j in videojuegos if j["id"] == id]
    return resultado if resultado else {"detail": "id no encontrado"}

@app.post("/videojuego")
async def agregar_videojuego(
    titulo: str = Body(min_length=2),
    año: int = Body(ge=1970, le=2100),
    genero: str = Body(min_length=3)
):
    if not titulo.strip() or not genero.strip():
        return {"detail": "no puede estar vacío"}
    id = max(videojuegos, key=lambda x: x["id"])["id"] + 1
    juego = {"id": id, "titulo": titulo, "año": año, "genero": genero, "activo": True}
    videojuegos.append(juego)
    return {"detail": "todo correcto", "videojuego añadido": juego}

@app.put("/videojuego/{id}")
async def modificar_videojuego(
    id: int = Path(gt=0, description="ID mayor a 0"),
    titulo: str = Body(min_length=2),
    año: int = Body(ge=1970, le=2100),
    genero: str = Body(min_length=3)
):
    for juego in videojuegos:
        if juego["id"] == id:
            juego["titulo"] = titulo
            juego["año"] = año
            juego["genero"] = genero
            return {"detail": "modificación hecha correctamente", "videojuego modificado": juego}
    return {"detail": "id no encontrado"}

@app.delete("/videojuego/{id}")
async def borrar_videojuego(
    id: int = Path(gt=0, description="ID mayor a 0"),
    logico: bool = Query(description="mantener registro", default=True)
):
    for juego in videojuegos:
        if juego["id"] == id:
            if logico:
                juego["activo"] = False
            else:
                videojuegos.remove(juego)
            return {"detail": "borrado correctamente", "videojuegos": videojuegos}
    return {"detail": "id no encontrado"}
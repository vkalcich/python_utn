from fastapi import FastAPI
from controller import HelloController, VentaController, EventoController

app = FastAPI()

app.include_router(HelloController.router)
app.include_router(VentaController.router)
app.include_router(EventoController.router)

@app.get("/")
def index():
    return {"message": "Hello World!"}
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router


app = FastAPI(
    title="BPMN AI"
)


app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


app.include_router(router)
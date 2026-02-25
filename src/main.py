from fastapi import FastAPI

from src.core.db import Base, engine

from src.posts.controllers import post_controller
from src.posts.models.author import AuthorORM  # noqa: F401
from src.posts.models.post import PostORM  # noqa: F401


def create_app() -> FastAPI:
    app: FastAPI = FastAPI(title="My Personal Post", version="0.1.0")
    Base.metadata.create_all(bind=engine)
    app.include_router(post_controller.router)
    return app


app = create_app()

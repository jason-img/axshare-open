from fastapi import FastAPI  # 用于类型提示，可以不要


def add_event_handle(app: FastAPI):
    app.add_event_handler("startup", create_connection)
    app.add_event_handler("shutdown", disconnect)


def create_connection():
    pass


def disconnect():
    pass

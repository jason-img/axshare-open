from fastapi import FastAPI  # 用于类型提示，可以不要


# fastapi-demo 在dao里定义的数据链接，暂时不用管他
# from dao.db import create_connection, disconnect


def add_event_handle(app: FastAPI):
    # app.add_event_handler("startup", create_connection)
    # app.add_event_handler("shutdown", disconnect)
    pass

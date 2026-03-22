from fastapi import FastAPI

from app.task_3_1 import router as router_3_1
from app.task_3_2 import router as router_3_2
from app.task_5_1 import router as router_5_1
from app.task_5_2 import router as router_5_2
from app.task_5_3 import router as router_5_3
from app.task_5_4 import router as router_5_4
from app.task_5_5 import router as router_5_5

app = FastAPI(title="KR2 FastAPI")

app.include_router(router_3_1)
app.include_router(router_3_2)
app.include_router(router_5_1)
app.include_router(router_5_2)
app.include_router(router_5_3)
app.include_router(router_5_4)
app.include_router(router_5_5)
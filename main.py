from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# --- 数据库相关导入 ---
from database import engine, Base


from routers.banner_router import banner_router
from routers.doctor_router import doctor_router
from routers.function_router import function_router
from routers.knowledge_router import knowledge_router
from routers.post_router import post_router
from routers.community_router import community_router
from routers.recommend_doctor_router  import recommend_doctor_router




GLOBAL_PREFIX = "/api"

app = FastAPI(title="首页图片与服务接口", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # 允许所有来源（H5/小程序/APP全都能访问）
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")

# 自动创建数据库表
Base.metadata.create_all(bind=engine)

# 注册路由
app.include_router(banner_router, prefix=GLOBAL_PREFIX)
app.include_router(doctor_router, prefix=GLOBAL_PREFIX)
app.include_router(function_router, prefix=GLOBAL_PREFIX)
app.include_router(knowledge_router, prefix=GLOBAL_PREFIX)
app.include_router(post_router, prefix=GLOBAL_PREFIX)
app.include_router(community_router, prefix=GLOBAL_PREFIX)

app.include_router(recommend_doctor_router, prefix=GLOBAL_PREFIX)



@app.get("/", summary="检查")
def root():
    return {
        "msg": "服务运行正常",
        "docs": "/docs",
        "available_endpoints": [

        ]
    }


# ====================== 新增启动代码 ======================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app="main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
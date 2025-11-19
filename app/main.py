#main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api import projects
from app.db.client import init_db
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
     # --- 启动逻辑 (Startup) ---
    print("正在启动应用... 连接 MongoDB...")
    await init_db()  # 初始化数据库连接和 Beanie
    yield # 应用开始运行，处理请求...
    
    # --- 关闭逻辑 (Shutdown) ---
    print("正在关闭应用... 清理资源...")
    # 如果以后有需要关闭的连接（如 Redis），可以在这里执行
    # MongoDB 的 Motor 客户端通常不需要显式关闭，但在复杂的应用中可以在这里处理

# 将 lifespan 参数传入 FastAPI 构造函数
app = FastAPI(title="AI Scriptwriter MVP", lifespan=lifespan)

app.include_router(projects.router, prefix="/projects", tags=["projects"])
origins = [
    "http://localhost",          # 允许来自 http://localhost 的请求
    "http://localhost:8080",     # 示例：允许来自 Vue/React 开发服务器的请求
    "http://localhost:3000",     # 示例：允许来自 React 开发服务器的请求
    "http://localhost:5173",     # 允许来自 Vite 开发服务器的请求
    "https://your.frontend.domain", # 示例：允许您生产环境的前端域名
]

# app.add_middleware() 用于向应用添加中间件。
# CORSMiddleware 是 FastAPI 提供的处理 CORS 的中间件。
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 允许访问的源
    allow_credentials=True, # 指示跨域请求时是否支持 cookie。默认为 False。
    allow_methods=["*"],    # 允许的 HTTP 方法，"*" 表示所有标准方法 (GET, POST, PUT, DELETE 等)
    allow_headers=["*"],    # 允许的 HTTP 请求头，"*" 表示允许所有请求头。
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the AI Scriptwriter MVP!"}
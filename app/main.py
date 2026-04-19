#main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import projects
from app.db.client import init_db, close_db
from app.core.config import Settings, check_environment, SecuritySettings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import ScriptwriterException

# 设置日志
setup_logging()
logger = get_logger("main")

# 创建FastAPI应用
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动逻辑
    logger.info("Starting AI Scriptwriter MVP application...")

    # 检查环境配置
    issues = check_environment()
    if issues:
        logger.error("Environment validation failed", issues=issues)
        raise RuntimeError(f"Configuration errors: {'; '.join(issues)}")

    try:
        # 初始化数据库连接
        logger.info("Connecting to MongoDB...")
        await init_db()
        logger.info("Database connection established")

        # 应用启动完成
        logger.info("Application startup completed successfully")
        yield

    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise

    # 关闭逻辑
    logger.info("Shutting down application...")
    # 清理资源（如果需要）
    try:
        await close_db()
        logger.info("Application shutdown completed")
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}")
        raise


# 创建FastAPI应用实例
settings = Settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered scriptwriting tool for murder mystery games",
    lifespan=lifespan,
    debug=settings.debug
)

# 配置CORS
cors_config = SecuritySettings.get_cors_config()
app.add_middleware(
    CORSMiddleware,
    **cors_config
)

# 注册路由
app.include_router(projects.router, prefix="/projects", tags=["projects"])

# 根路径
@app.get("/")
async def read_root():
    """根路径"""
    return {
        "message": "Welcome to the AI Scriptwriter MVP!",
        "version": settings.app_version,
        "status": "running"
    }


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "version": settings.app_version,
        "timestamp": logger.logger.handlers[0].formatter.formatTime(
            logger.logger.makeRecord("health", 20, "", 0, "Health check", (), None)
        ) if logger.logger.handlers else "unknown"
    }


# 全局异常处理器
@app.exception_handler(ScriptwriterException)
async def scriptwriter_exception_handler(request, exc: ScriptwriterException):
    """处理自定义异常"""
    logger.error(
        "Scriptwriter exception occurred",
        error_code=exc.error_code,
        message=exc.message,
        details=exc.details
    )

    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """处理通用异常"""
    logger.error(
        "Unexpected exception occurred",
        exception_type=type(exc).__name__,
        message=str(exc)
    )

    # 尝试使用恢复策略
    try:
        from .core.exceptions import recovery_manager
        context = {
            "request_path": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__
        }
        recovery_result = await recovery_manager.handle_exception(exc, context)

        if recovery_result:
            logger.info("Successfully recovered from exception")
            return JSONResponse(
                status_code=200,
                content={
                    "message": "Request completed with fallback response",
                    "data": recovery_result
                }
            )
    except Exception as recovery_error:
        logger.error(f"Recovery failed: {str(recovery_error)}")

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "details": str(exc) if settings.debug else "Please contact support"
            }
        }
    )


# 中间件：请求日志
@app.middleware("http")
async def log_requests(request, call_next):
    """记录请求日志"""
    import time

    start_time = time.time()

    # 记录请求开始
    logger.log_api_request(
        method=request.method,
        endpoint=str(request.url.path),
        user_id=request.headers.get("X-User-ID")
    )

    try:
        response = await call_next(request)

        # 记录请求完成
        duration = int((time.time() - start_time) * 1000)
        logger.info(
            "Request completed",
            method=request.method,
            endpoint=str(request.url.path),
            status_code=response.status_code,
            duration_ms=duration
        )

        return response

    except Exception as e:
        # 记录请求失败
        duration = int((time.time() - start_time) * 1000)
        logger.error(
            "Request failed",
            method=request.method,
            endpoint=str(request.url.path),
            duration_ms=duration,
            error=str(e)
        )
        raise


# 如果是调试模式，添加开发工具
if settings.debug:
    from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html

    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui_html():
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - Swagger UI",
            oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        )

    @app.get("/redoc", include_in_schema=False)
    async def redoc_html():
        return get_redoc_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - ReDoc"
        )
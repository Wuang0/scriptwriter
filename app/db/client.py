import os
import dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from app.models.project import Project

dotenv.load_dotenv()

# 全局客户端引用，用于连接管理
_motor_client = None
_database = None


async def init_db():
    """初始化数据库连接和 Beanie ODM"""
    global _motor_client, _database

    _motor_client = AsyncIOMotorClient(os.environ.get("MONGO_CONNECTION_STRING"))
    _database = _motor_client[os.environ.get("MONGO_DATABASE_NAME")]

    # 将beanie文档模型注册到数据库
    await init_beanie(database=_database, document_models=[Project])
    print("数据库初始化完成")


async def close_db():
    """关闭数据库连接"""
    global _motor_client, _database

    if _motor_client is not None:
        await _motor_client.close()
        print("数据库连接已关闭")
        _motor_client = None
        _database = None


def get_database():
    """获取数据库实例"""
    if _database is None:
        raise RuntimeError("数据库未初始化，请先调用 init_db()")
    return _database
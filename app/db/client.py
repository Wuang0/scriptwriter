import os
import dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from app.models.project import Project

dotenv.load_dotenv()

async def init_db():
    """初始化数据库连接和 Beanie ODM"""
    client = AsyncIOMotorClient(os.environ.get("MONGO_CONNECTION_STRING"))
    database = client[os.environ.get("MONGO_DATABASE_NAME")]

    #将beanie文档模型注册到数据库
    await init_beanie(database=database, document_models=[Project])
    print("数据库初始化完成")
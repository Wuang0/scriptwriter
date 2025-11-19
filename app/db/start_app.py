import subprocess
import time
import sys
import os
import socket

# --- 1. 请根据您的环境修改此处的配置 ---

# MongoDB 的可执行文件路径
# Windows 示例: "C:/Program Files/MongoDB/Server/7.0/bin/mongod.exe"
# macOS/Linux 示例 (通常在系统 PATH 中，留空即可): "" 或 "mongod"
MONGO_EXE_PATH = "C:\\AAAAAXINAN\\mongodb-win32-x86_64-windows-8.0.0\\bin\\mongod.exe" 

# MongoDB 的数据存储目录
# Windows 示例: "C:/data/db"
# macOS/Linux 示例: "/var/lib/mongodb" 或 "/data/db"
MONGO_DB_PATH = "C:\\AAAAAXINAN\\aaaa_models_tool\\scriptwriter\\app\\data\\db"

# FastAPI 应用的启动命令 (不需要修改，除非您的主文件不叫 main.py)
FASTAPI_COMMAND = "uvicorn app.main:app --reload"

# MongoDB 健康检查配置
MONGO_HOST = "localhost"
MONGO_PORT = 27017
CHECK_TIMEOUT_SECONDS = 15 # 检查 MongoDB 启动状态的超时时间

# -------------------- 配置结束 --------------------

def is_windows():
    """判断是否为 Windows 系统"""
    return sys.platform == "win32"

def get_mongo_command():
    """根据操作系统获取 MongoDB 启动命令"""
    exe = MONGO_EXE_PATH
    # 如果是类 Unix 系统且路径未配置，则假定 mongod 在系统 PATH 中
    if not is_windows() and not exe:
        exe = "mongod"
        
    if not os.path.exists(exe) and not is_in_path(exe):
        print(f"错误: 找不到 MongoDB 可执行文件 '{exe}'。")
        print("请检查 MONGO_EXE_PATH 配置是否正确，或者 mongod 是否已添加到系统环境变量 PATH 中。")
        return None
        
    return [exe, "--dbpath", MONGO_DB_PATH]

def is_in_path(program):
    """检查程序是否存在于系统 PATH 中"""
    for path in os.environ["PATH"].split(os.pathsep):
        exe_file = os.path.join(path, program)
        if os.path.isfile(exe_file) and os.access(exe_file, os.X_OK):
            return True
    return False

def check_mongodb_ready(host, port):
    """检查 MongoDB 端口是否可以连接"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1) # 设置1秒超时
    try:
        s.connect((host, port))
        s.close()
        return True
    except (socket.timeout, ConnectionRefusedError):
        return False

def run():
    """主执行函数"""
    mongo_process = None
    fastapi_process = None

    mongo_command = get_mongo_command()
    if not mongo_command:
        sys.exit(1)

    try:
        # 1. 启动 MongoDB
        print(f"🚀 正在尝试启动 MongoDB...")
        print(f"   执行命令: {' '.join(mongo_command)}")
        mongo_process = subprocess.Popen(mongo_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 2. 检查 MongoDB 是否成功启动
        print(f"⏳ 正在等待 MongoDB 在 {MONGO_HOST}:{MONGO_PORT} 上就绪...")
        start_time = time.time()
        is_ready = False
        while time.time() - start_time < CHECK_TIMEOUT_SECONDS:
            if check_mongodb_ready(MONGO_HOST, MONGO_PORT):
                print(f"✅ MongoDB 已成功启动！ (耗时 {time.time() - start_time:.2f} 秒)")
                is_ready = True
                break
            time.sleep(1) # 每隔1秒检查一次
        
        if not is_ready:
            print(f"❌ 错误: 在 {CHECK_TIMEOUT_SECONDS} 秒内 MongoDB 未能成功启动。")
            # 尝试从进程输出中获取错误信息
            stdout, stderr = mongo_process.communicate(timeout=2)
            if stderr:
                print("--- MongoDB 错误信息 ---")
                print(stderr.decode('utf-8', errors='ignore'))
            return

        # 3. 启动 FastAPI 应用
        print("\n🚀 正在启动 FastAPI 应用...")
        # 在 Windows 上使用 shell=True 可以更好地处理 uvicorn 命令
        # 在 Linux/macOS 上，将命令拆分为列表更安全
        fastapi_cmd_list = FASTAPI_COMMAND.split()
        fastapi_process = subprocess.Popen(fastapi_cmd_list, shell=is_windows())
        
        # 等待 FastAPI 进程结束 (例如，用户按 Ctrl+C)
        fastapi_process.wait()

    except KeyboardInterrupt:
        print("\n🛑 检测到 Ctrl+C，正在关闭应用...")
    except Exception as e:
        print(f"\n❌ 发生未知错误: {e}")
    finally:
        # 4. 清理和关闭进程
        print("\n🧹 正在执行清理工作...")
        if fastapi_process and fastapi_process.poll() is None:
            print("   -> 正在终止 FastAPI 进程...")
            fastapi_process.terminate()
            fastapi_process.wait()
        
        if mongo_process and mongo_process.poll() is None:
            print("   -> 正在终止 MongoDB 进程...")
            mongo_process.terminate()
            mongo_process.wait()
            print("✅ 所有进程已安全关闭。")

if __name__ == "__main__":
    run()
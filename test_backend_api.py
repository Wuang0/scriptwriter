#!/usr/bin/env python3
"""
后端API测试脚本
用于验证后端API端点是否正常工作
"""

import asyncio
import aiohttp
import json
from typing import Dict, Any, Optional
from datetime import datetime


class BackendAPITester:
    """后端API测试器"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = None
        self.test_results = []
        self.created_project_id = None

    def log(self, message: str, level: str = "INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = {"timestamp": timestamp, "level": level, "message": message}
        self.test_results.append(log_entry)

        symbols = {
            "INFO": "ℹ️",
            "SUCCESS": "✓",
            "ERROR": "✗",
            "WARNING": "⚠️"
        }

        symbol = symbols.get(level, "")
        print(f"[{timestamp}] {symbol} {message}")

    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        if self.session:
            await self.session.close()

    async def api_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """发送API请求"""
        method = method.upper()
        url = f"{self.base_url}{endpoint}"

        self.log(f"{method} {url}", "INFO")

        try:
            if method == "GET":
                async with self.session.get(url) as response:
                    return await self._handle_response(response)
            elif method == "POST":
                async with self.session.post(url, json=data) as response:
                    return await self._handle_response(response)
            elif method == "DELETE":
                async with self.session.delete(url) as response:
                    return await self._handle_response(response)
            else:
                raise ValueError(f"不支持的HTTP方法: {method}")

        except aiohttp.ClientError as e:
            self.log(f"请求失败: {str(e)}", "ERROR")
            raise

    async def _handle_response(self, response: aiohttp.ClientResponse) -> Dict[str, Any]:
        """处理HTTP响应"""
        try:
            content_type = response.headers.get('Content-Type', '')
            if 'application/json' in content_type:
                data = await response.json()
            else:
                data = await response.text()

            if response.ok:
                self.log(f"响应成功 ({response.status})", "SUCCESS")
                return data
            else:
                self.log(f"响应失败 ({response.status}): {data}", "ERROR")
                raise Exception(f"HTTP {response.status}: {data}")

        except Exception as e:
            self.log(f"响应处理失败: {str(e)}", "ERROR")
            raise

    async def test_health_check(self) -> bool:
        """测试健康检查端点"""
        self.log("测试健康检查端点...", "INFO")
        try:
            data = await self.api_request("GET", "/health")
            self.log(f"健康检查通过: {data}", "SUCCESS")
            return True
        except Exception:
            self.log("健康检查失败", "ERROR")
            return False

    async def test_create_project(self) -> Optional[str]:
        """测试创建项目"""
        project_data = {
            "name": f"测试项目_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "initial_prompt": "这是一个测试项目的初始创意描述，用于验证后端API功能。"
        }

        self.log(f"创建项目: {project_data['name']}", "INFO")

        try:
            data = await self.api_request("POST", "/projects", project_data)
            self.created_project_id = data.get("project_id")

            if self.created_project_id:
                self.log(f"项目创建成功，ID: {self.created_project_id}", "SUCCESS")
                self.log(f"项目状态: {data.get('status')}", "INFO")
                self.validate_project_response(data)
                return self.created_project_id
            else:
                self.log("项目创建失败：未返回project_id", "ERROR")
                return None

        except Exception as e:
            self.log(f"项目创建失败: {str(e)}", "ERROR")
            return None

    def validate_project_response(self, project: Dict[str, Any]) -> None:
        """验证项目响应数据结构"""
        required_fields = ["project_id", "name", "status", "graph_state"]
        optional_fields = ["initial_prompt", "description", "created_at", "updated_at"]

        # 检查必需字段
        for field in required_fields:
            if field in project:
                self.log(f"✓ 必需字段存在: {field} ({type(project[field]).__name__})", "SUCCESS")
            else:
                self.log(f"✗ 缺少必需字段: {field}", "ERROR")

        # 检查可选字段
        for field in optional_fields:
            if field in project:
                self.log(f"✓ 可选字段存在: {field} ({type(project[field]).__name__})", "SUCCESS")

        # 验证graph_state结构
        if "graph_state" in project:
            self.validate_graph_state(project["graph_state"])

    def validate_graph_state(self, graph_state: Dict[str, Any]) -> None:
        """验证graph_state数据结构"""
        expected_stages = ["worldview", "characters", "trick", "clues", "script", "review"]
        required_fields = ["current_stage", "decision", "error"]

        # 检查各阶段数据
        for stage in expected_stages:
            if stage in graph_state:
                self.log(f"✓ 阶段存在: {stage}", "SUCCESS")
                stage_data = graph_state[stage]
                if isinstance(stage_data, dict):
                    for field in ["draft", "final", "feedback"]:
                        if field in stage_data:
                            self.log(f"  ✓ {stage}.{field} 存在", "SUCCESS")
                else:
                    self.log(f"  ✗ {stage} 数据格式错误", "ERROR")
            else:
                self.log(f"⚠️ 阶段数据缺失: {stage}", "WARNING")

        # 检查必需字段
        for field in required_fields:
            if field in graph_state:
                self.log(f"✓ graph_state.{field} 存在", "SUCCESS")
            else:
                self.log(f"✗ graph_state.{field} 缺失", "ERROR")

    async def test_get_projects(self) -> list:
        """测试获取项目列表"""
        self.log("获取项目列表...", "INFO")
        try:
            projects = await self.api_request("GET", "/projects")
            self.log(f"获取项目列表成功，共 {len(projects)} 个项目", "SUCCESS")
            return projects
        except Exception as e:
            self.log(f"获取项目列表失败: {str(e)}", "ERROR")
            return []

    async def test_get_project(self, project_id: str) -> Optional[Dict]:
        """测试获取单个项目"""
        self.log(f"获取项目详情: {project_id}", "INFO")
        try:
            project = await self.api_request("GET", f"/projects/{project_id}")
            self.log("获取项目详情成功", "SUCCESS")
            return project
        except Exception as e:
            self.log(f"获取项目详情失败: {str(e)}", "ERROR")
            return None

    async def test_submit_feedback(self, project_id: str) -> Optional[Dict]:
        """测试提交反馈"""
        feedback_data = {
            "feedback": {
                "worldview": {
                    "feedback": "ACCEPT",
                    "final": "测试最终内容"
                }
            }
        }

        self.log(f"提交反馈: {project_id}", "INFO")
        try:
            project = await self.api_request("POST", f"/projects/{project_id}/feedback", feedback_data)
            self.log("提交反馈成功", "SUCCESS")
            return project
        except Exception as e:
            self.log(f"提交反馈失败: {str(e)}", "ERROR")
            return None

    async def test_delete_project(self, project_id: str) -> bool:
        """测试删除项目"""
        self.log(f"删除项目: {project_id}", "INFO")
        try:
            result = await self.api_request("DELETE", f"/projects/{project_id}")
            self.log("删除项目成功", "SUCCESS")
            return True
        except Exception as e:
            self.log(f"删除项目失败: {str(e)}", "ERROR")
            return False

    async def run_all_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        self.log("=" * 50, "INFO")
        self.log("开始后端API测试套件", "INFO")
        self.log("=" * 50, "INFO")

        try:
            # 1. 测试健康检查
            health_ok = await self.test_health_check()
            if not health_ok:
                self.log("健康检查失败，停止后续测试", "ERROR")
                return {"success": False, "test_results": self.test_results}

            # 2. 测试创建项目
            project_id = await self.test_create_project()
            if not project_id:
                self.log("项目创建失败，停止后续测试", "ERROR")
                return {"success": False, "test_results": self.test_results}

            # 3. 测试获取项目列表
            projects = await self.test_get_projects()

            # 4. 测试获取单个项目
            if project_id:
                project = await self.test_get_project(project_id)

            # 5. 测试提交反馈
            if project_id:
                await self.test_submit_feedback(project_id)

            # 6. 清理：删除测试项目
            if project_id:
                self.log("清理测试数据...", "INFO")
                await self.test_delete_project(project_id)

            self.log("=" * 50, "SUCCESS")
            self.log("所有测试完成！", "SUCCESS")
            self.log("=" * 50, "SUCCESS")

            return {
                "success": True,
                "test_results": self.test_results,
                "created_project_id": project_id
            }

        except Exception as e:
            self.log("=" * 50, "ERROR")
            self.log(f"测试套件执行失败: {str(e)}", "ERROR")
            self.log("=" * 50, "ERROR")
            return {"success": False, "test_results": self.test_results}

    def get_test_results(self) -> list:
        """获取测试结果"""
        return self.test_results

    def save_test_results(self, filename: str = "test_results.json"):
        """保存测试结果到文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, ensure_ascii=False, indent=2)
        self.log(f"测试结果已保存到 {filename}", "SUCCESS")


async def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="后端API测试工具")
    parser.add_argument("--url", default="http://localhost:8000", help="后端API基础URL")
    parser.add_argument("--output", help="输出测试结果到文件")

    args = parser.parse_args()

    print("后端API测试工具")
    print(f"目标URL: {args.url}")
    print("-" * 50)

    async with BackendAPITester(args.url) as tester:
        results = await tester.run_all_tests()

        if args.output:
            tester.save_test_results(args.output)

        if results["success"]:
            print("\n✓ 所有测试通过")
        else:
            print("\n✗ 部分测试失败，请检查日志")

    print("\n测试完成！")


if __name__ == "__main__":
    asyncio.run(main())

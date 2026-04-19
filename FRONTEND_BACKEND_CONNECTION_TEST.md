# 前后端连接测试文档

## 项目概述

这是一个基于 FastAPI (Python) 和 React (JavaScript) 的前后端分离项目。本文档详细说明如何测试前后端连接和数据传输匹配性。

## 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: MongoDB + Motor + Beanie ODM
- **状态机**: LangGraph
- **端口**: 8000

### 前端
- **框架**: React 19
- **构建工具**: Vite 7
- **状态管理**: Zustand
- **HTTP 客户端**: Axios
- **开发端口**: 5173

## 连接配置

### 后端 CORS 配置

后端已在 `app/main.py` 中配置 CORS：

```python
cors_config = SecuritySettings.get_cors_config()
app.add_middleware(CORSMiddleware, **cors_config)
```

### 前端代理配置

前端在 `vite.config.js` 中配置了代理：

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, ''),
    },
  },
}
```

这意味着前端的 `/api` 请求会被代理到后端的 `http://localhost:8000`。

## API 端点对照表

| 前端调用 | 后端路由 | 方法 | 说明 |
|-----------|---------|------|------|
| `/api/projects` | `/projects` | POST | 创建新项目 |
| `/api/projects` | `/projects` | GET | 获取项目列表 |
| `/api/projects/:id` | `/projects/:id` | GET | 获取项目详情 |
| `/api/projects/:id/feedback` | `/projects/:id/feedback` | POST | 提交反馈 |
| `/api/projects/:id/regenerate` | `/projects/:id/regenerate` | POST | 重新生成 |
| `/api/projects/:id/status` | `/projects/:id/status` | GET | 获取项目状态 |
| `/api/projects/:id/preview` | `/projects/:id/preview` | GET | 获取项目预览 |
| `/api/projects/:id` | `/projects/:id` | DELETE | 删除项目 |
| `/api/projects/agents/available` | `/projects/agents/available` | GET | 获取可用代理 |

## 数据模型匹配分析

### 项目数据结构

#### 后端模型 (`app/models/project.py`)

```python
class Project(Document):
    id: PydanticObjectId
    project_id: str
    name: str
    initial_prompt: Optional[str]
    status: str
    graph_state: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
```

#### 前端期望的数据结构

```javascript
{
  project_id: string,
  name: string,
  status: string,
  graph_state: {
    [stage]: {
      draft: string | null,
      final: string | null,
      feedback: string | null
    },
    current_stage: string,
    decision: string | null,
    error: string | null,
    created_at: string,
    updated_at: string
  },
  created_at: string | undefined,
  updated_at: string | undefined,
  description: string | undefined  // 与 initial_prompt 相同
}
```

### 数据转换

后端在 `Project.to_response()` 方法中处理数据转换：

```python
def to_response(self):
    return {
        "project_id": self.project_id,
        "name": self.name,
        "initial_prompt": self.initial_prompt,
        "description": self.initial_prompt,  # 添加description字段
        "status": self.status,
        "created_at": self.created_at.isoformat() if self.created_at else None,
        "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        "graph_state": self.graph_state
    }
```

### 状态数据结构

#### 后端定义 (`app/core/state.py`)

```python
class ScriptState(TypedDict, total=False):
    project_id: Optional[str]
    initial_prompt: str
    worldview: StageData
    characters: StageData
    trick: StageData
    clues: StageData
    script: StageData
    review: StageData
    current_stage: Literal["worldview", "characters", "trick", "clues", "script", "review", "completed"]
    decision: Optional[str]
    error: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]

class StageData(TypedDict):
    draft: Optional[str]
    final: Optional[str]
    feedback: Optional[str]
```

#### 前端使用

前端期望的数据结构与后端定义基本一致，但在某些组件中做了特殊处理：

1. **ScriptStage.jsx**: 对剧本数据做了复杂的转换，处理新旧数据格式兼容性
2. **ReviewStage.jsx**: 对审查数据做了结构化处理
3. **WorldviewStage.jsx**: 直接使用 `project.graph_state.worldview`

## 测试步骤

### 1. 环境准备

#### 启动后端

```bash
# 在项目根目录
cd C:\AAAAAXINAN\aaaa_models_tool\scriptwriter

# 确保环境变量配置正确
# 检查 .env 文件是否存在

# 安装依赖（如果需要）
pip install -r requirements.txt

# 启动后端服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 启动前端

```bash
# 在前端目录
cd C:\AAAAAXINAN\aaaa_models_tool\scriptwriter\frontend

# 安装依赖（如果需要）
npm install

# 启动前端开发服务器
npm run dev
```

### 2. 基础连接测试

#### 方法1: 使用浏览器开发者工具

1. 打开浏览器，访问 `http://localhost:5173`
2. 打开开发者工具 (F12)
3. 切换到 Console 标签
4. 运行以下代码：

```javascript
// 基础连接测试
fetch('/api/health')
  .then(response => response.json())
  .then(data => console.log('✓ 后端连接正常:', data))
  .catch(error => console.error('✗ 连接失败:', error));
```

#### 方法2: 使用提供的测试工具

1. 在浏览器中访问应用
2. 打开开发者工具 Console
3. 运行以下代码：

```javascript
// 创建测试器实例
const tester = new APITester();

// 运行完整测试套件
tester.runAllTests().then(results => {
  console.log('测试结果:', results);
});
```

### 3. 详细功能测试

#### 3.1 创建项目测试

```javascript
// 测试创建项目
fetch('/api/projects', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    name: '测试项目',
    initial_prompt: '这是一个测试项目的初始创意描述，用于验证前后端数据传输。'
  })
})
  .then(response => response.json())
  .then(data => {
    console.log('✓ 项目创建成功:', data);
    console.log('项目ID:', data.project_id);
    console.log('状态:', data.status);
    console.log('graph_state结构:', Object.keys(data.graph_state));
    return data.project_id;
  })
  .catch(error => console.error('✗ 创建失败:', error));
```

#### 3.2 获取项目列表测试

```javascript
// 测试获取项目列表
fetch('/api/projects')
  .then(response => response.json())
  .then(data => {
    console.log('✓ 获取项目列表成功:', data);
    console.log('项目数量:', data.length);
    return data;
  })
  .catch(error => console.error('✗ 获取失败:', error));
```

#### 3.3 提交反馈测试

```javascript
// 首先获取项目ID，然后提交反馈
const projectId = 'YOUR_PROJECT_ID'; // 替换为实际的项目ID

fetch(`/api/projects/${projectId}/feedback`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    feedback: {
      worldview: {
        feedback: 'ACCEPT',
        final: '测试最终内容'
      }
    }
  })
})
  .then(response => response.json())
  .then(data => {
    console.log('✓ 提交反馈成功:', data);
    console.log('新状态:', data.status);
    return data;
  })
  .catch(error => console.error('✗ 提交失败:', error));
```

## 常见问题排查

### 问题1: CORS 错误

**症状**: 浏览器控制台显示跨域错误

**解决方案**:
1. 检查后端 CORS 配置是否正确
2. 确认 `allow_origins` 设置包含前端地址
3. 检查 `allow_methods` 和 `allow_headers` 配置

### 问题2: 连接超时

**症状**: 请求长时间无响应

**解决方案**:
1. 确认后端服务正在运行
2. 检查端口是否正确 (8000)
3. 增加前端请求超时时间

### 问题3: 数据结构不匹配

**症状**: 前端无法正确显示数据

**解决方案**:
1. 使用浏览器开发者工具检查响应数据
2. 对比前端期望的数据结构和后端返回的数据
3. 检查 `Project.to_response()` 方法

### 问题4: 代理配置问题

**症状**: 前端请求路径错误

**解决方案**:
1. 检查 `vite.config.js` 中的代理配置
2. 确认 `target` 地址正确
3. 检查 `rewrite` 规则是否正确

## 数据验证检查清单

### 前端组件数据使用

- [ ] DashboardPage.jsx - 正确使用 project.graph_state
- [ ] WorldviewStage.jsx - 正确提取 worldview 数据
- [ ] CharacterStage.jsx - 正确提取 characters 数据
- [ ] TrickStage.jsx - 正确提取 trick 数据
- [ ] ClueStage.jsx - 正确提取 clues 数据
- [ ] ScriptStage.jsx - 正确处理 script 数据格式转换
- [ ] ReviewStage.jsx - 正确处理 review 数据

### API 端点验证

- [ ] POST /projects - 创建项目
- [ ] GET /projects - 获取项目列表
- [ ] GET /projects/:id - 获取项目详情
- [ ] POST /projects/:id/feedback - 提交反馈
- [ ] DELETE /projects/:id - 删除项目
- [ ] GET /projects/:id/status - 获取状态
- [ ] GET /projects/agents/available - 获取代理信息

### 数据模型一致性

- [ ] Project.project_id 格式一致
- [ ] Project.status 格式一致
- [ ] graph_state 各阶段数据结构一致
- [ ] 日期时间格式统一使用 ISO 格式
- [ ] 错误处理格式一致

## 性能测试

### 请求响应时间

- 创建项目: 预期 5-30 秒 (包含 AI 生成)
- 获取列表: 预期 < 1 秒
- 获取详情: 预期 < 1 秒
- 提交反馈: 预期 5-30 秒 (包含 AI 处理)

### 数据量测试

- 大型 graph_state 数据传输
- 多项目列表加载性能
- Markdown 内容渲染性能

## 安全测试

- [ ] SQL 注入防护 (虽然使用 MongoDB)
- [ ] XSS 攻击防护
- [ ] CSRF 令牌验证
- [ ] API 访问权限控制
- [ ] 敏感信息过滤

## 测试报告模板

```markdown
# 前后端连接测试报告

## 测试环境
- 后端版本:
- 前端版本:
- 测试时间:
- 测试人员:

## 测试结果

### 连接测试
- 结果: [通过/失败]
- 详情:

### 数据模型测试
- 结果: [通过/失败]
- 详情:

### 功能测试
- 创建项目: [通过/失败]
- 获取列表: [通过/失败]
- 获取详情: [通过/失败]
- 提交反馈: [通过/失败]
- 删除项目: [通过/失败]

### 性能测试
- 平均响应时间:
- 并发测试结果:

### 发现的问题
1.
2.

### 建议
1.
2.
```

## 自动化测试建议

1. **单元测试**: 为前后端 API 端点编写单元测试
2. **集成测试**: 编写端到端测试用例
3. **性能测试**: 使用工具进行负载测试
4. **CI/CD**: 将测试集成到持续集成流程

## 总结

本文档提供了完整的前后端连接测试指南，包括：

1. 连接配置说明
2. API 端点对照
3. 数据模型分析
4. 详细的测试步骤
5. 问题排查指南
6. 数据验证检查清单

按照本文档的步骤进行测试，可以确保前后端连接正常且数据传输匹配。

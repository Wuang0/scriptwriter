# AI Scriptwriter MVP - 后端 API 文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **API 前缀**: `/api/v1` (可选)
- **内容类型**: `application/json`

---

## 目录

1. [项目 API](#项目-api)
   - [创建项目](#创建项目)
   - [获取项目](#获取项目)
   - [列出项目](#列出项目)
   - [提交反馈](#提交反馈)
   - [重新生成阶段](#重新生成阶段)
   - [获取项目状态](#获取项目状态)
   - [获取项目预览](#获取项目预览)
   - [删除项目](#删除项目)
2. [代理 API](#代理-api)
   - [获取可用代理](#获取可用代理)
3. [数据模型](#数据模型)
   - [配置参数模型](#配置参数模型)
   - [响应模型](#响应模型)
4. [枚举类型](#枚举类型)
5. [错误处理](#错误处理)

---

## 项目 API

### 创建项目

创建新的剧本杀项目并启动AI生成流程。

**请求**
```
POST /projects/
```

**请求体**
```json
{
  "name": "迷雾山庄的复仇",
  "initial_prompt": "一个发生在1930年代民国时期庄园的密室杀人案件，凶手是管家，动机是为家族复仇..."
}
```

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| name | string | 是 | 项目名称，1-100字符 |
| initial_prompt | string | 是 | 初始创意提示，10-1000字符 |

**响应** `201 Created`
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "迷雾山庄的复仇",
  "status": "reviewing_worldview",
  "graph_state": {
    "project_id": "550e8400-e29b-41d4-a716-446655440000",
    "initial_prompt": "一个发生在1930年代民国时期庄园的密室杀人案件...",
    "worldview_config": null,
    "character_config": null,
    "trick_config": null,
    "clue_config": null,
    "script_config": null,
    "review_config": null,
    "worldview": {
      "draft": {...},
      "final": null,
      "feedback": null
    },
    "characters": {...},
    "trick": {...},
    "clues": {...},
    "script": {...},
    "review": {...},
    "current_stage": "worldview",
    "decision": null,
    "error": null
  }
}
```

---

### 获取项目

根据项目ID获取项目详情。

**请求**
```
GET /projects/{project_id}
```

**路径参数**
| 参数 | 类型 | 描述 |
|------|------|------|
| project_id | string | 项目UUID |

**响应** `200 OK`
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "迷雾山庄的复仇",
  "status": "reviewing_characters",
  "graph_state": {...}
}
```

---

### 列出项目

获取项目列表，支持分页和状态筛选。

**请求**
```
GET /projects/?status={status}&page={page}&size={size}
```

**查询参数**
| 参数 | 类型 | 默认值 | 描述 |
|------|------|--------|------|
| status | string | null | 按状态筛选 |
| page | integer | 1 | 页码 (>=1) |
| size | integer | 20 | 每页大小 (1-100) |

**响应** `200 OK`
```json
[
  {
    "project_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "迷雾山庄的复仇",
    "status": "completed",
    "graph_state": {...}
  },
  ...
]
```

---

### 提交反馈

提交用户反馈并继续AI生成流程。

**请求**
```
POST /projects/{project_id}/feedback
```

**请求体**
```json
{
  "feedback": {
    "worldview": {
      "feedback": "世界观设定需要增加更多细节，特别是关于庄园的历史背景...",
      "final": null
    }
  }
}
```

| 字段 | 类型 | 描述 |
|------|------|------|
| feedback | object | 反馈数据，键为阶段名，值为该阶段的更新数据 |

**阶段数据字段**
| 字段 | 类型 | 描述 |
|------|------|------|
| draft | string/obj | 草稿内容 |
| final | string/obj | 最终内容 |
| feedback | string | 用户反馈 |

**响应** `200 OK`
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "迷雾山庄的复仇",
  "status": "reviewing_characters",
  "graph_state": {...}
}
```

---

### 重新生成阶段

重新生成指定阶段的内容。

**请求**
```
POST /projects/{project_id}/regenerate
```

**请求体**
```json
{
  "stage": "worldview"
}
```

**有效阶段值**
- `worldview` - 世界观
- `characters` - 角色
- `trick` - 诡计
- `clues` - 线索
- `script` - 剧本
- `review` - 审查

**响应** `200 OK`
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "迷雾山庄的复仇",
  "status": "reviewing_worldview",
  "graph_state": {...}
}
```

---

### 获取项目状态

获取项目的详细状态信息。

**请求**
```
GET /projects/{project_id}/status
```

**响应** `200 OK`
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "迷雾山庄的复仇",
  "status": "reviewing_characters",
  "current_stage": "characters",
  "has_draft": true,
  "has_final": false,
  "has_feedback": false,
  "decision": null,
  "error": null,
  "updated_at": "2024-01-15T10:30:00"
}
```

---

### 获取项目预览

获取项目指定阶段的预览内容。

**请求**
```
GET /projects/{project_id}/preview?stage={stage}
```

**查询参数**
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| stage | string | 否 | 阶段名称 |

**响应** `200 OK`
```json
{
  "stage": "worldview",
  "draft": {...},
  "final": null,
  "feedback": null
}
```

---

### 删除项目

删除指定项目。

**请求**
```
DELETE /projects/{project_id}
```

**响应** `200 OK`
```json
{
  "message": "Project deleted successfully"
}
```

---

## 代理 API

### 获取可用代理

获取所有可用的AI代理信息。

**请求**
```
GET /projects/agents/available
```

**响应** `200 OK`
```json
{
  "worldview": {
    "name": "世界观架构师",
    "stage": "worldview"
  },
  "characters": {
    "name": "角色设计师",
    "stage": "characters"
  },
  "trick": {
    "name": "诡计大师",
    "stage": "trick"
  },
  "clues": {
    "name": "线索编织者",
    "stage": "clues"
  },
  "script": {
    "name": "剧本撰写师",
    "stage": "script"
  },
  "review": {
    "name": "剧本审查师",
    "stage": "review"
  }
}
```

---

## 数据模型

### 配置参数模型

#### WorldviewConfig - 世界观配置

```typescript
interface WorldviewConfig {
  theme: string;                    // 主题
  era: string;                      // 时代背景 (见EraType枚举)
  era_detail?: string;              // 时代细节
  location_type: string;            // 地点类型 (见LocationType枚举)
  location_name?: string;           // 地点名称
  plot_style: string;               // 剧情风格 (见PlotStyle枚举)
  difficulty: string;               // 难度等级 (见DifficultyLevel枚举)
  player_count: number;             // 玩家人数
  special_elements?: string[];      // 特殊元素
  additional_requirements?: string; // 额外要求
  rag_context?: string;             // RAG上下文
}
```

#### CharacterConfig - 角色配置

```typescript
interface CharacterRoleConfig {
  name: string;           // 角色名称
  function: string;       // 角色功能 (见RoleFunction枚举)
  secret?: string;        // 秘密
  motivation?: string;    // 动机
  stance?: string;        // 立场
}

interface CharacterConfig {
  player_count: number;                    // 玩家人数
  role_distribution?: CharacterRoleConfig[]; // 角色分配
  special_requirements?: string;           // 特殊要求
  relationship_complexity: string;         // 关系复杂度
  generate_backstory: boolean;             // 是否生成背景故事
}
```

#### TrickConfig - 诡计配置

```typescript
interface TrickConfig {
  trick_type: string;          // 诡计类型 (见TrickType枚举)
  difficulty: string;          // 难度
  use_rag: boolean;            // 是否使用RAG
  special_requirements?: string; // 特殊要求
  rag_context?: string;        // RAG上下文
}
```

#### ClueConfig - 线索配置

```typescript
interface ClueConfig {
  clue_count: number;          // 线索数量
  layer_distribution?: {       // 层次分布
    "表层": number;
    "深层": number;
    "核心": number;
  };
  special_requirements?: string; // 特殊要求
  balance_control: boolean;    // 平衡控制
}
```

#### ScriptConfig - 剧本配置

```typescript
interface ScriptRoleConfig {
  role_name: string;           // 角色名称
  include_personal_story: boolean; // 包含个人故事
  include_secrets: boolean;    // 包含秘密
  include_objectives: boolean; // 包含目标
  include_task_guidance: boolean; // 包含任务指引
  word_count_min: number;      // 最小字数
  word_count_max: number;      // 最大字数
}

interface ScriptConfig {
  generate_individual_scripts: boolean;  // 生成个人剧本
  role_configs?: ScriptRoleConfig[];     // 角色配置
  include_timeline: boolean;             // 包含时间线
  include_story_background: boolean;     // 包含故事背景
  include_game_rules: boolean;           // 包含游戏规则
  special_requirements?: string;         // 特殊要求
}
```

#### ReviewConfig - 审查配置

```typescript
interface ReviewConfig {
  check_types: string[];       // 检查类型列表
  strict_mode: boolean;        // 严格模式
  check_timeline_paradox: boolean;   // 检查时间悖论
  check_causality_conflict: boolean; // 检查因果矛盾
  check_setting_conflict: boolean;   // 检查设定冲突
  check_evidence_chain: boolean;     // 检查证据链
  check_character_behavior: boolean; // 检查角色行为
  special_requirements?: string;     // 特殊要求
}
```

---

### 响应模型

#### ProjectResponse

```typescript
interface ProjectResponse {
  project_id: string;
  name: string;
  status: string;
  graph_state: ScriptState;
}
```

#### ProjectStatusResponse

```typescript
interface ProjectStatusResponse {
  project_id: string;
  name: string;
  status: string;
  current_stage: string;
  has_draft: boolean;
  has_final: boolean;
  has_feedback: boolean;
  decision: string | null;
  error: string | null;
  updated_at: string | null;
}
```

#### StageData

```typescript
interface StageData {
  draft: any | null;     // 草稿内容
  final: any | null;     // 最终内容
  feedback: string | null; // 用户反馈
}
```

#### ScriptState

```typescript
interface ScriptState {
  project_id: string | null;
  initial_prompt: string;
  
  worldview_config: WorldviewConfig | null;
  character_config: CharacterConfig | null;
  trick_config: TrickConfig | null;
  clue_config: ClueConfig | null;
  script_config: ScriptConfig | null;
  review_config: ReviewConfig | null;

  worldview: StageData;
  characters: StageData;
  trick: StageData;
  clues: StageData;
  script: StageData;
  review: StageData;

  current_stage: "worldview" | "characters" | "trick" | "clues" | "script" | "review" | "completed";
  decision: string | null;
  error: string | null;

  created_at: string | null;
  updated_at: string | null;
}
```

---

## 枚举类型

### EraType - 时代背景

| 值 | 描述 |
|---|------|
| ANCIENT | 古代 |
| MING_QING | 明清 |
| REPUBLIC | 民国 |
| MODERN | 现代 |
| FUTURE | 未来 |
| CYBERPUNK | 赛博朋克 |
| FANTASY | 奇幻 |
| OTHER | 其他 |

### LocationType - 地点类型

| 值 | 描述 |
|---|------|
| MANSION | 庄园 |
| HOTEL | 酒店 |
| SCHOOL | 学校 |
| HOSPITAL | 医院 |
| TEMPLE | 寺庙 |
| VILLAGE | 村庄 |
| CITY | 城市 |
| ISLAND | 岛屿 |
| TRAIN | 列车 |
| SHIP | 轮船 |
| OTHER | 其他 |

### PlotStyle - 剧情风格

| 值 | 描述 |
|---|------|
| CLASSIC | 经典推理 |
| SUSPENSE | 悬疑惊悚 |
| HORROR | 恐怖 |
| COMEDY | 喜剧 |
| ROMANCE | 爱情 |
| POLITICS | 权谋 |
| SUPERNATURAL | 超自然 |
| PSYCHOLOGICAL | 心理 |
| OTHER | 其他 |

### DifficultyLevel - 难度等级

| 值 | 描述 |
|---|------|
| EASY | 简单 |
| MEDIUM | 中等 |
| HARD | 困难 |
| EXPERT | 专家 |

### RoleFunction - 角色功能

| 值 | 描述 |
|---|------|
| KILLER | 凶手 |
| DETECTIVE | 侦探 |
| RED_HERRING | 误导位 |
| KEY_WITNESS | 关键证人 |
| SUSPECT | 嫌疑人 |
| BYSTANDER | 旁观者 |

### TrickType - 诡计类型

| 值 | 描述 |
|---|------|
| LOCKED_ROOM | 密室诡计 |
| ALIBI | 不在场证明 |
| POISON | 毒杀诡计 |
| DISGUISE | 伪装诡计 |
| PSYCHOLOGICAL | 心理诡计 |
| TIMING | 时间诡计 |
| MECHANICAL | 机械诡计 |
| OTHER | 其他 |

### ClueLayer - 线索层次

| 值 | 描述 |
|---|------|
| SURFACE | 表层 |
| DEEP | 深层 |
| CORE | 核心 |

### ReviewCheckType - 审查检查类型

| 值 | 描述 |
|---|------|
| TIMELINE | 时间线校验 |
| CHARACTER_BEHAVIOR | 角色行为校验 |
| MURDER_PROCESS | 作案过程校验 |
| DEATH_TIME | 死亡时间校验 |
| EVIDENCE_CHAIN | 证据链校验 |
| CAUSALITY | 因果关系校验 |
| SETTING_CONFLICT | 设定冲突校验 |

---

## 错误处理

### 错误响应格式

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "错误描述",
    "details": "详细信息"
  }
}
```

### 常见错误码

| HTTP状态码 | 错误码 | 描述 |
|-----------|--------|------|
| 400 | VALIDATION_ERROR | 请求参数验证失败 |
| 404 | NOT_FOUND | 资源不存在 |
| 500 | AI_GENERATION_FAILED | AI生成失败 |
| 500 | INTERNAL_SERVER_ERROR | 服务器内部错误 |

### 项目状态说明

| 状态 | 描述 |
|------|------|
| reviewing_worldview | 正在审查世界观 |
| reviewing_characters | 正在审查角色 |
| reviewing_trick | 正在审查诡计 |
| reviewing_clues | 正在审查线索 |
| reviewing_script | 正在审查剧本 |
| reviewing_review | 正在进行最终审查 |
| completed | 已完成 |
| error_{stage} | {stage}阶段出错 |

---

## 使用示例

### 完整工作流示例

```javascript
// 1. 创建项目
const createResponse = await fetch('http://localhost:8000/projects/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: '迷雾山庄的复仇',
    initial_prompt: '一个发生在1930年代民国时期庄园的密室杀人案件...'
  })
});
const project = await createResponse.json();

// 2. 获取项目状态
const statusResponse = await fetch(`http://localhost:8000/projects/${project.project_id}/status`);
const status = await statusResponse.json();

// 3. 提交反馈
const feedbackResponse = await fetch(`http://localhost:8000/projects/${project.project_id}/feedback`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    feedback: {
      worldview: {
        feedback: '世界观设定需要更多细节...'
      }
    }
  })
});

// 4. 重新生成某个阶段
const regenerateResponse = await fetch(`http://localhost:8000/projects/${project.project_id}/regenerate`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ stage: 'worldview' })
});
```

### 带配置参数创建项目

```javascript
// 注意：当前API不支持在创建时传入配置参数
// 配置参数需要通过 graph_state 直接设置
// 或者在未来的API版本中添加支持

// 获取项目后修改 graph_state
const project = await createProject({...});
project.graph_state.worldview_config = {
  theme: '复仇',
  era: '民国',
  location_type: '庄园',
  plot_style: '经典推理',
  difficulty: '中等',
  player_count: 5
};
```

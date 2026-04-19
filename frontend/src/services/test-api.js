// 前后端数据传输匹配测试工具
import axios from 'axios';

const API_BASE_URL = '/api';

class APITester {
  constructor() {
    this.api = axios.create({
      baseURL: API_BASE_URL,
      timeout: 120000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.testResults = [];
  }

  log(message, type = 'info') {
    const timestamp = new Date().toISOString();
    const logEntry = { timestamp, message, type };
    this.testResults.push(logEntry);

    const styles = {
      info: 'color: #2196F3',
      success: 'color: #4CAF50',
      error: 'color: #F44336',
      warning: 'color: #FF9800'
    };

    console.log(
      `%c[${timestamp}] ${message}`,
      styles[type] || styles.info
    );
  }

  async testConnection() {
    this.log('开始前后端连接测试...', 'info');

    try {
      // 测试根路径
      this.log('测试根路径连接...', 'info');
      const rootResponse = await this.api.get('/');
      this.log(`根路径连接成功: ${JSON.stringify(rootResponse.data)}`, 'success');

      // 测试健康检查
      this.log('测试健康检查端点...', 'info');
      const healthResponse = await this.api.get('/health');
      this.log(`健康检查成功: ${JSON.stringify(healthResponse.data)}`, 'success');

      return true;
    } catch (error) {
      this.log(`连接测试失败: ${error.message}`, 'error');
      if (error.response) {
        this.log(`响应状态: ${error.response.status}`, 'error');
        this.log(`响应数据: ${JSON.stringify(error.response.data)}`, 'error');
      }
      return false;
    }
  }

  async testCreateProject() {
    this.log('开始项目创建测试...', 'info');

    const testProjectData = {
      name: '测试项目',
      initial_prompt: '这是一个测试项目的初始创意，用于验证前后端数据传输。'
    };

    try {
      this.log(`发送创建项目请求: ${JSON.stringify(testProjectData)}`, 'info');
      const response = await this.api.post('/projects', testProjectData);
      this.log(`项目创建成功`, 'success');

      // 验证响应数据结构
      this.validateProjectResponse(response.data);

      return response.data;
    } catch (error) {
      this.log(`项目创建失败: ${error.message}`, 'error');
      if (error.response) {
        this.log(`响应状态: ${error.response.status}`, 'error');
        this.log(`响应数据: ${JSON.stringify(error.response.data)}`, 'error');
      }
      throw error;
    }
  }

  validateProjectResponse(project) {
    this.log('验证项目响应数据结构...', 'info');

    const requiredFields = ['project_id', 'name', 'status', 'graph_state'];
    const optionalFields = ['initial_prompt', 'description', 'created_at', 'updated_at'];

    // 检查必需字段
    requiredFields.forEach(field => {
      if (project[field] === undefined) {
        this.log(`缺少必需字段: ${field}`, 'error');
      } else {
        this.log(`✓ 必需字段存在: ${field} (${typeof project[field]})`, 'success');
      }
    });

    // 检查可选字段
    optionalFields.forEach(field => {
      if (project[field] !== undefined) {
        this.log(`✓ 可选字段存在: ${field} (${typeof project[field]})`, 'success');
      } else {
        this.log(`⚠ 可选字段缺失: ${field}`, 'warning');
      }
    });

    // 验证graph_state结构
    if (project.graph_state) {
      this.validateGraphState(project.graph_state);
    }
  }

  validateGraphState(graphState) {
    this.log('验证graph_state数据结构...', 'info');

    const expectedStages = ['worldview', 'characters', 'trick', 'clues', 'script', 'review'];
    const requiredFields = ['current_stage', 'decision', 'error', 'created_at', 'updated_at'];

    // 检查各阶段数据结构
    expectedStages.forEach(stage => {
      if (graphState[stage]) {
        this.log(`✓ 阶段存在: ${stage}`, 'success');
        const stageData = graphState[stage];
        const stageFields = ['draft', 'final', 'feedback'];

        stageFields.forEach(field => {
          if (stageData[field] !== undefined) {
            this.log(`  ✓ ${stage}.${field} 存在 (${typeof stageData[field]})`, 'success');
          } else {
            this.log(`  ✗ ${stage}.${field} 缺失`, 'error');
          }
        });
      } else {
        this.log(`⚠ 阶段数据缺失: ${stage}`, 'warning');
      }
    });

    // 检查必需字段
    requiredFields.forEach(field => {
      if (graphState[field] !== undefined) {
        this.log(`✓ graph_state.${field} 存在 (${typeof graphState[field]})`, 'success');
      } else {
        this.log(`✗ graph_state.${field} 缺失`, 'error');
      }
    });
  }

  async testGetProjects() {
    this.log('开始获取项目列表测试...', 'info');

    try {
      const response = await this.api.get('/projects');
      this.log(`获取项目列表成功，共 ${response.data.length} 个项目`, 'success');

      if (response.data.length > 0) {
        this.log('验证第一个项目的数据结构...', 'info');
        this.validateProjectResponse(response.data[0]);
      }

      return response.data;
    } catch (error) {
      this.log(`获取项目列表失败: ${error.message}`, 'error');
      throw error;
    }
  }

  async testGetProject(projectId) {
    this.log(`开始获取项目详情测试 (ID: ${projectId})...`, 'info');

    try {
      const response = await this.api.get(`/projects/${projectId}`);
      this.log(`获取项目详情成功`, 'success');
      this.validateProjectResponse(response.data);
      return response.data;
    } catch (error) {
      this.log(`获取项目详情失败: ${error.message}`, 'error');
      throw error;
    }
  }

  async testSubmitFeedback(projectId) {
    this.log(`开始提交反馈测试 (ID: ${projectId})...`, 'info');

    const feedbackData = {
      feedback: {
        worldview: {
          feedback: 'ACCEPT',
          final: '测试最终内容'
        }
      }
    };

    try {
      this.log(`提交反馈数据: ${JSON.stringify(feedbackData)}`, 'info');
      const response = await this.api.post(`/projects/${projectId}/feedback`, feedbackData);
      this.log(`提交反馈成功`, 'success');
      this.validateProjectResponse(response.data);
      return response.data;
    } catch (error) {
      this.log(`提交反馈失败: ${error.message}`, 'error');
      throw error;
    }
  }

  async runAllTests() {
    this.log('====================================', 'info');
    this.log('开始完整的前后端连接测试套件', 'info');
    this.log('====================================', 'info');

    let createdProjectId = null;

    try {
      // 1. 测试连接
      const connectionSuccess = await this.testConnection();
      if (!connectionSuccess) {
        throw new Error('基础连接测试失败，停止后续测试');
      }

      // 2. 测试创建项目
      const createdProject = await this.testCreateProject();
      createdProjectId = createdProject.project_id;

      // 3. 测试获取项目列表
      await this.testGetProjects();

      // 4. 测试获取特定项目
      if (createdProjectId) {
        await this.testGetProject(createdProjectId);
      }

      // 5. 测试提交反馈
      if (createdProjectId) {
        await this.testSubmitFeedback(createdProjectId);
      }

      this.log('====================================', 'success');
      this.log('所有测试完成！', 'success');
      this.log('====================================', 'success');

    } catch (error) {
      this.log('====================================', 'error');
      this.log('测试套件执行失败', 'error');
      this.log('====================================', 'error');
      throw error;
    }

    return {
      success: true,
      createdProjectId,
      testResults: this.testResults
    };
  }

  getTestResults() {
    return this.testResults;
  }
}

// 导出供外部使用
export default APITester;

// 如果直接运行此文件，执行测试
if (typeof window !== 'undefined') {
  // 在浏览器环境中，将测试器暴露到全局
  window.APITester = APITester;

  console.log('APITester已加载到全局环境');
  console.log('使用方法：');
  console.log('1. const tester = new APITester()');
  console.log('2. await tester.runAllTests()');
}

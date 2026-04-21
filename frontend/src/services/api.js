import axios from 'axios';

const API_BASE_URL = '/api';

// 创建axios实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 增加到2分钟
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    console.log('发送请求:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    console.log('收到响应:', response.status, response.config.url);
    return response.data;
  },
  (error) => {
    console.error('API错误:', error.response?.data || error.message);

    if (error.response?.status === 500) {
      throw new Error('服务器内部错误，请稍后重试');
    } else if (error.response?.status === 422) {
      // 处理验证错误
      const detail = error.response?.data?.detail;
      if (Array.isArray(detail) && detail.length > 0) {
        const validationError = detail[0];
        if (validationError.type === 'string_too_short') {
          const fieldName = validationError.loc[1];
          const minLength = validationError.ctx.min_length;
          const fieldNames = {
            name: '项目名称',
            initial_prompt: '创作灵感'
          };
          throw new Error(`${fieldNames[fieldName] || fieldName}至少需要${minLength}个字符`);
        }
      }
      throw new Error('输入数据格式不正确，请检查输入内容');
    } else if (error.response?.status === 404) {
      throw new Error('项目未找到');
    } else if (error.code === 'ECONNABORTED') {
      throw new Error('请求超时，请检查网络连接');
    }

    throw new Error(error.response?.data?.detail || error.message || '请求失败');
  }
);

// 项目相关API
export const projectAPI = {
  // 创建新项目
  createProject: async (projectData) => {
    try {
      const response = await api.post('/projects', projectData);
      return response;
    } catch (error) {
      console.error('创建项目失败:', error);
      throw error;
    }
  },

  // 获取项目详情
  getProject: async (projectId) => {
    try {
      const response = await api.get(`/projects/${projectId}`);
      return response;
    } catch (error) {
      console.error('获取项目失败:', error);
      throw error;
    }
  },

  // 获取所有项目列表
  listProjects: async (params = {}) => {
    try {
      const response = await api.get('/projects', { params });
      return response;
    } catch (error) {
      console.error('获取项目列表失败:', error);
      throw error;
    }
  },

  // 提交反馈并继续项目
  submitFeedback: async (projectId, feedbackData) => {
    try {
      const response = await api.post(`/projects/${projectId}/feedback`, {
        feedback: feedbackData
      });
      return response;
    } catch (error) {
      console.error('提交反馈失败:', error);
      throw error;
    }
  },

  // 重新生成指定阶段
  regenerateStage: async (projectId, stage) => {
    try {
      const response = await api.post(`/projects/${projectId}/regenerate`, { stage });
      return response;
    } catch (error) {
      console.error('重新生成阶段失败:', error);
      throw error;
    }
  },

  // 获取项目状态
  getProjectStatus: async (projectId) => {
    try {
      const response = await api.get(`/projects/${projectId}/status`);
      return response;
    } catch (error) {
      console.error('获取项目状态失败:', error);
      throw error;
    }
  },

  // 获取项目预览
  getProjectPreview: async (projectId, stage = null) => {
    try {
      const params = stage ? { stage } : {};
      const response = await api.get(`/projects/${projectId}/preview`, { params });
      return response;
    } catch (error) {
      console.error('获取项目预览失败:', error);
      throw error;
    }
  },

  // 删除项目
  deleteProject: async (projectId) => {
    try {
      const response = await api.delete(`/projects/${projectId}`);
      return response;
    } catch (error) {
      console.error('删除项目失败:', error);
      throw error;
    }
  },

  // 获取可用的AI代理
  getAvailableAgents: async () => {
    try {
      const response = await api.get('/projects/agents/available');
      return response;
    } catch (error) {
      console.error('获取代理列表失败:', error);
      throw error;
    }
  }
};

export default api;
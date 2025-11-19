import { create } from 'zustand';
import { projectAPI } from '@/services/api';

const useProjectStore = create((set, get) => ({
  // 状态
  projects: [],
  currentProject: null,
  isLoading: false,
  error: null,

  // 清除错误
  clearError: () => set({ error: null }),

  // 设置加载状态
  setLoading: (loading) => set({ isLoading: loading }),

  // 获取所有项目
  fetchProjects: async () => {
    try {
      set({ isLoading: true, error: null });
      const projects = await projectAPI.listProjects();
      set({ projects, isLoading: false });
      return projects;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  // 创建项目
  createProject: async (projectData) => {
    try {
      set({ isLoading: true, error: null });
      const newProject = await projectAPI.createProject(projectData);

      // 更新项目列表
      set(state => ({
        projects: [newProject, ...state.projects],
        currentProject: newProject,
        isLoading: false
      }));

      return newProject;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  // 获取单个项目
  fetchProject: async (projectId) => {
    try {
      set({ isLoading: true, error: null });
      const project = await projectAPI.getProject(projectId);
      set({ currentProject: project, isLoading: false });
      return project;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  // 提交反馈
  submitFeedback: async (projectId, feedbackData) => {
    try {
      set({ isLoading: true, error: null });
      const updatedProject = await projectAPI.submitFeedback(projectId, feedbackData);

      // 更新当前项目和项目列表中的对应项
      set(state => ({
        currentProject: updatedProject,
        projects: state.projects.map(p =>
          p.project_id === projectId ? updatedProject : p
        ),
        isLoading: false
      }));

      return updatedProject;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  // 设置当前项目
  setCurrentProject: (project) => set({ currentProject: project }),

  // 重置状态
  reset: () => set({
    projects: [],
    currentProject: null,
    isLoading: false,
    error: null
  })
}));

export default useProjectStore;
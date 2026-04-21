import { create } from 'zustand';
import { projectAPI } from '@/services/api';

const useProjectStore = create((set) => ({
  projects: [],
  currentProject: null,
  projectStatus: null,
  isLoading: false,
  error: null,

  clearError: () => set({ error: null }),

  setLoading: (loading) => set({ isLoading: loading }),

  fetchProjects: async (params = {}) => {
    try {
      set({ isLoading: true, error: null });
      const projects = await projectAPI.listProjects(params);
      set({ projects, isLoading: false });
      return projects;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  createProject: async (projectData) => {
    try {
      set({ isLoading: true, error: null });
      const newProject = await projectAPI.createProject(projectData);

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

  submitFeedback: async (projectId, feedbackData) => {
    try {
      set({ isLoading: true, error: null });
      const updatedProject = await projectAPI.submitFeedback(projectId, feedbackData);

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

  regenerateStage: async (projectId, stage) => {
    try {
      set({ isLoading: true, error: null });
      const updatedProject = await projectAPI.regenerateStage(projectId, stage);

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

  fetchProjectStatus: async (projectId) => {
    try {
      set({ isLoading: true, error: null });
      const status = await projectAPI.getProjectStatus(projectId);
      set({ projectStatus: status, isLoading: false });
      return status;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  deleteProject: async (projectId) => {
    try {
      set({ isLoading: true, error: null });
      await projectAPI.deleteProject(projectId);

      set(state => ({
        projects: state.projects.filter(p => p.project_id !== projectId),
        currentProject: state.currentProject?.project_id === projectId ? null : state.currentProject,
        isLoading: false
      }));

      return true;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  setCurrentProject: (project) => set({ currentProject: project }),

  reset: () => set({
    projects: [],
    currentProject: null,
    projectStatus: null,
    isLoading: false,
    error: null
  })
}));

export default useProjectStore;
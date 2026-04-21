// src/pages/DashboardPage.jsx

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import toast from 'react-hot-toast';
import useProjectStore from '@/stores/projectStore';
import WorldviewStage from '@/components/WorldviewStage';
import CharacterStage from '@/components/CharacterStage';
import TrickStage from '@/components/TrickStage';
import ClueStage from '@/components/ClueStage';
import ScriptStage from '@/components/ScriptStage';
import ReviewStage from '@/components/ReviewStage';

const DashboardPage = () => {
  const [projectName, setProjectName] = useState('');
  const [initialPrompt, setInitialPrompt] = useState('');
  const [activeTab, setActiveTab] = useState('worldview');

  // 状态映射函数 - 与ProjectsPage保持一致
  const getStatusText = (status) => {
    // 处理包含ProjectStage类名的状态（如 "reviewing_ProjectStage.WORLDVIEW"）
    let cleanStatus;
    if (status.includes('.')) {
      // 对于 "reviewing_ProjectStage.TRICK"，提取出 "TRICK" 然后加上 "reviewing_"
      const stageName = status.split('.').pop().toLowerCase();
      cleanStatus = `reviewing_${stageName}`;
    } else {
      cleanStatus = status;
    }

    const statusMap = {
      'reviewing_worldview': '世界观创建',
      'reviewing_characters': '角色塑造',
      'reviewing_trick': '核心诡计',
      'reviewing_clues': '线索分发',
      'reviewing_script': '剧本生成',
      'reviewing_review': '最终审查',
      'completed': '已完成'
    };
    return statusMap[cleanStatus] || status || '未知状态';
  };

  const getStatusColor = (status) => {
    // 处理包含ProjectStage类名的状态
    let cleanStatus;
    if (status.includes('.')) {
      // 对于 "reviewing_ProjectStage.TRICK"，提取出 "TRICK" 然后加上 "reviewing_"
      const stageName = status.split('.').pop().toLowerCase();
      cleanStatus = `reviewing_${stageName}`;
    } else {
      cleanStatus = status;
    }

    const colorMap = {
      'reviewing_worldview': 'badge-warning',
      'reviewing_characters': 'badge-info',
      'reviewing_trick': 'badge-error',
      'reviewing_clues': 'badge-secondary',
      'reviewing_script': 'badge-accent',
      'reviewing_review': 'badge-success',
      'completed': 'badge-primary'
    };
    return colorMap[cleanStatus] || 'badge-ghost';
  };

  const {
    currentProject,
    isLoading,
    error,
    projects,
    fetchProjects,
    createProject,
    submitFeedback,
    regenerateStage,
    deleteProject,
    setCurrentProject,
    clearError
  } = useProjectStore();

  const handleCreateProject = async () => {
    if (!projectName.trim()) {
      toast.error('请输入项目名称');
      return;
    }

    if (!initialPrompt.trim()) {
      toast.error('请输入创作灵感');
      return;
    }

    if (initialPrompt.trim().length < 10) {
      toast.error('创作灵感至少需要10个字符，请详细描述您的创意');
      return;
    }

    try {
      clearError();
      const project = await createProject({
        name: projectName.trim(),
        initial_prompt: initialPrompt.trim()
      });

      toast.success('项目创建成功！正在生成世界观...');
      console.log('创建的项目:', project);
    } catch (error) {
      toast.error(error.message);
    }
  };

  const handleFeedbackSubmit = async (stage, feedbackData) => {
    if (!currentProject) return;

    try {
      clearError();
      await submitFeedback(
        currentProject.project_id,
        feedbackData
      );

      toast.success(`${stage}反馈提交成功！`);

      const stageOrder = {
        'worldview': 'characters',
        'characters': 'trick',
        'trick': 'clues',
        'clues': 'script',
        'script': 'review',
        'review': null
      };

      if (stageOrder[stage]) {
        setActiveTab(stageOrder[stage]);
      }
    } catch (error) {
      toast.error(error.message);
    }
  };

  const handleRegenerateStage = async (stage) => {
    if (!currentProject) return;

    try {
      clearError();
      await regenerateStage(currentProject.project_id, stage);
      toast.success(`${stage}已重新生成！`);
    } catch (error) {
      toast.error(error.message);
    }
  };

  const handleDeleteProject = async (projectId) => {
    if (!window.confirm('确定要删除这个项目吗？此操作不可撤销。')) {
      return;
    }

    try {
      clearError();
      await deleteProject(projectId);
      toast.success('项目已删除');
    } catch (error) {
      toast.error(error.message);
    }
  };

  // 页面初始化：获取项目列表
  useEffect(() => {
    const initializePage = async () => {
      try {
        const storedProjects = await fetchProjects();
        if (storedProjects && storedProjects.length > 0) {
          // 可以在这里添加项目选择逻辑，比如选择最新的项目
          console.log('发现已有项目:', storedProjects.length, '个');
        }
      } catch (error) {
        console.log('初始化项目列表失败:', error);
        // 不显示错误，因为可能只是没有项目
      }
    };

    initializePage();
  }, [fetchProjects]);

  return (
    <div className="container mx-auto p-4">
      {/* 错误提示 */}
      {error && (
        <div className="alert alert-error mb-4">
          <span>{error}</span>
        </div>
      )}

      {!currentProject ? (
        /* 项目创建阶段 */
        <div className="max-w-4xl mx-auto">
          {/* 现有项目列表 */}
          {projects && projects.length > 0 && (
            <div className="mb-8">
              <h3 className="text-xl font-semibold mb-4">已有项目</h3>
              <div className="grid gap-4">
                {projects.map((project) => (
                  <div key={project.project_id} className="card bg-base-100 shadow-md">
                    <div className="card-body p-4">
                      <div className="flex justify-between items-center">
                        <div>
                          <h4 className="font-semibold">{project.name}</h4>
                          <div className={`badge ${getStatusColor(project.status)} badge-sm mt-1`}>
                            {getStatusText(project.status)}
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <button
                            className="btn btn-primary btn-sm"
                            onClick={() => {
                              setCurrentProject(project);
                              if (project.status === 'reviewing_characters' || project.status === 'completed') {
                                setActiveTab('characters');
                              } else if (project.status === 'reviewing_trick') {
                                setActiveTab('trick');
                              } else if (project.status === 'reviewing_clues') {
                                setActiveTab('clues');
                              } else if (project.status === 'reviewing_script') {
                                setActiveTab('script');
                              } else if (project.status === 'reviewing_review') {
                                setActiveTab('review');
                              } else {
                                setActiveTab('worldview');
                              }
                            }}
                          >
                            继续创作
                          </button>
                          <button
                            className="btn btn-error btn-sm btn-outline"
                            onClick={() => handleDeleteProject(project.project_id)}
                            disabled={isLoading}
                          >
                            删除
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 创建新项目表单 */}
          <div className="card bg-base-200 shadow-xl">
            <div className="card-body">
              <h2 className="card-title text-2xl mb-6">创建新的剧本杀项目</h2>

              <div className="form-control">
                <label className="label">
                  <span className="label-text font-medium">项目名称</span>
                </label>
                <input
                  type="text"
                  className="input input-bordered w-full"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder="给你的剧本杀起个名字"
                  disabled={isLoading}
                />
              </div>

              <div className="form-control">
                <label className="label">
                  <span className="label-text font-medium">创作灵感</span>
                </label>
                <textarea
                  className="textarea textarea-bordered h-32 resize-none"
                  value={initialPrompt}
                  onChange={(e) => setInitialPrompt(e.target.value)}
                  placeholder="描述你的创意想法，比如：赛博朋克背景下的推理故事、民国时期的家族秘案..."
                  disabled={isLoading}
                />
              </div>

              <div className="card-actions justify-end mt-6">
                <button
                  className="btn btn-primary"
                  onClick={handleCreateProject}
                  disabled={isLoading}
                >
                  {isLoading ? (
                    <>
                      <span className="loading loading-spinner"></span>
                      创建中...
                    </>
                  ) : (
                    '开始创作'
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>
      ) : (
        /* 创作阶段 */
        <div>
          {/* 项目头部信息 */}
          <div className="mb-6">
            <div className="bg-base-200 rounded-lg p-4">
              <h1 className="text-2xl font-bold">{currentProject.name}</h1>
              <div className={`badge ${getStatusColor(currentProject.status)} mt-2`}>
                状态: {getStatusText(currentProject.status)}
              </div>
            </div>
          </div>

          {/* 创作阶段标签页 */}
          <div className="tabs tabs-lift">
            <input
              type="radio"
              name="creation_tabs"
              className="tab"
              aria-label="世界观与概念的共创"
              checked={activeTab === 'worldview'}
              onChange={() => setActiveTab('worldview')}
            />
            <div className={`tab-content bg-base-100 border-base-300 p-6 rounded-b-lg ${
              activeTab === 'worldview' ? 'block' : 'hidden'
            }`}>
              <WorldviewStage
                project={currentProject}
                onSubmitFeedback={(feedback) => handleFeedbackSubmit('worldview', feedback)}
                onRegenerate={() => handleRegenerateStage('worldview')}
                isLoading={isLoading}
              />
            </div>

            <input
              type="radio"
              name="creation_tabs"
              className="tab"
              aria-label="角色的塑造与关系编织"
              checked={activeTab === 'characters'}
              onChange={() => setActiveTab('characters')}
            />
            <div className={`tab-content bg-base-100 border-base-300 p-6 rounded-b-lg ${
              activeTab === 'characters' ? 'block' : 'hidden'
            }`}>
              <CharacterStage
                project={currentProject}
                onSubmitFeedback={(feedback) => handleFeedbackSubmit('characters', feedback)}
                onRegenerate={() => handleRegenerateStage('characters')}
                isLoading={isLoading}
              />
            </div>

            <input
              type="radio"
              name="creation_tabs"
              className="tab"
              aria-label="核心诡计与案件设计"
              checked={activeTab === 'trick'}
              onChange={() => setActiveTab('trick')}
            />
            <div className={`tab-content bg-base-100 border-base-300 p-6 rounded-b-lg ${
              activeTab === 'trick' ? 'block' : 'hidden'
            }`}>
              <TrickStage
                project={currentProject}
                onSubmitFeedback={(feedback) => handleFeedbackSubmit('trick', feedback)}
                onRegenerate={() => handleRegenerateStage('trick')}
                isLoading={isLoading}
              />
            </div>

            <input
              type="radio"
              name="creation_tabs"
              className="tab"
              aria-label="线索的编织与分发"
              checked={activeTab === 'clues'}
              onChange={() => setActiveTab('clues')}
            />
            <div className={`tab-content bg-base-100 border-base-300 p-6 rounded-b-lg ${
              activeTab === 'clues' ? 'block' : 'hidden'
            }`}>
              <ClueStage
                project={currentProject}
                onSubmitFeedback={(feedback) => handleFeedbackSubmit('clues', feedback)}
                onRegenerate={() => handleRegenerateStage('clues')}
                isLoading={isLoading}
              />
            </div>

            <input
              type="radio"
              name="creation_tabs"
              className="tab"
              aria-label="剧本生成"
              checked={activeTab === 'script'}
              onChange={() => setActiveTab('script')}
            />
            <div className={`tab-content bg-base-100 border-base-300 p-6 rounded-b-lg ${
              activeTab === 'script' ? 'block' : 'hidden'
            }`}>
              <ScriptStage
                project={currentProject}
                onSubmitFeedback={(feedback) => handleFeedbackSubmit('script', feedback)}
                onRegenerate={() => handleRegenerateStage('script')}
                isLoading={isLoading}
              />
            </div>

            <input
              type="radio"
              name="creation_tabs"
              className="tab"
              aria-label="最终审查"
              checked={activeTab === 'review'}
              onChange={() => setActiveTab('review')}
            />
            <div className={`tab-content bg-base-100 border-base-300 p-6 rounded-b-lg ${
              activeTab === 'review' ? 'block' : 'hidden'
            }`}>
              <ReviewStage
                project={currentProject}
                onSubmitFeedback={(feedback) => handleFeedbackSubmit('review', feedback)}
                onRegenerate={() => handleRegenerateStage('review')}
                isLoading={isLoading}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DashboardPage;
import React, { useState, useEffect } from 'react';
import { Plus, Calendar, Users, BookOpen, MoreHorizontal, Eye, Edit, Trash2 } from 'lucide-react';
import useProjectStore from '@/stores/projectStore';
import toast from 'react-hot-toast';

const ProjectsPage = () => {
  const { projects, isLoading, fetchProjects, deleteProject } = useProjectStore();
  const [dropdownOpen, setDropdownOpen] = useState(null);

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  const handleDeleteProject = async (projectId, projectName) => {
    if (window.confirm(`确定要删除项目"${projectName}"吗？此操作不可恢复。`)) {
      try {
        await deleteProject(projectId);
        toast.success('项目已删除');
      } catch {
        toast.error('删除项目失败');
      }
      setDropdownOpen(null);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '未知时间';
    return new Date(dateString).toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getStatusText = (status) => {
    const statusMap = {
      'reviewing_worldview': '世界观创建',
      'reviewing_characters': '角色塑造',
      'reviewing_trick': '核心诡计',
      'reviewing_clues': '线索分发',
      'reviewing_script': '剧本生成',
      'reviewing_review': '最终审查',
      'completed': '已完成'
    };
    return statusMap[status] || status || '未知状态';
  };

  const getStatusColor = (status) => {
    const colorMap = {
      'reviewing_worldview': 'badge-warning',
      'reviewing_characters': 'badge-info',
      'reviewing_trick': 'badge-error',
      'reviewing_clues': 'badge-secondary',
      'reviewing_script': 'badge-accent',
      'reviewing_review': 'badge-success',
      'completed': 'badge-primary'
    };
    return colorMap[status] || 'badge-ghost';
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="loading loading-spinner loading-lg"></div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* 页面标题和操作 */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">我的项目</h1>
          <p className="text-base-content/80 mt-2">管理您的所有剧本杀创作项目</p>
        </div>
        <div className="mt-4 sm:mt-0">
          <button className="btn btn-primary btn-sm sm:btn-md gap-2">
            <Plus className="w-4 h-4" />
            新建项目
          </button>
        </div>
      </div>

      {/* 项目统计 */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div className="stat bg-base-100 rounded-lg shadow-sm">
          <div className="stat-figure text-primary">
            <BookOpen className="w-6 h-6" />
          </div>
          <div className="stat-title">总项目数</div>
          <div className="stat-value text-primary">{projects?.length || 0}</div>
        </div>
        <div className="stat bg-base-100 rounded-lg shadow-sm">
          <div className="stat-figure text-success">
            <Users className="w-6 h-6" />
          </div>
          <div className="stat-title">进行中</div>
          <div className="stat-value text-success">
            {projects?.filter(p => p.status !== 'completed').length || 0}
          </div>
        </div>
        <div className="stat bg-base-100 rounded-lg shadow-sm">
          <div className="stat-figure text-accent">
            <Calendar className="w-6 h-6" />
          </div>
          <div className="stat-title">本周创建</div>
          <div className="stat-value text-accent">0</div>
        </div>
        <div className="stat bg-base-100 rounded-lg shadow-sm">
          <div className="stat-figure text-info">
            <Eye className="w-6 h-6" />
          </div>
          <div className="stat-title">已完成</div>
          <div className="stat-value text-info">
            {projects?.filter(p => p.status === 'completed').length || 0}
          </div>
        </div>
      </div>

      {/* 项目列表 */}
      <div className="bg-base-100 rounded-lg shadow-sm">
        {projects?.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12">
            <BookOpen className="w-16 h-16 text-base-content/70 mb-4" />
            <h3 className="text-xl font-semibold text-gray-300 mb-2">还没有项目</h3>
            <p className="text-base-content/70 mb-6">创建您的第一个剧本杀项目开始创作吧</p>
            <button className="btn btn-primary">
              <Plus className="w-4 h-4" />
              创建项目
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="table table-zebra w-full">
              <thead>
                <tr>
                  <th className="text-gray-300">项目名称</th>
                  <th className="text-gray-300">状态</th>
                  <th className="text-gray-300">创建时间</th>
                  <th className="text-gray-300">最后修改</th>
                  <th className="text-gray-300 text-right">操作</th>
                </tr>
              </thead>
              <tbody>
                {projects?.map((project) => (
                  <tr key={project.project_id} className="hover:bg-base-200">
                    <td>
                      <div>
                        <div className="font-medium text-gray-100">{project.name}</div>
                        {project.description && (
                          <div className="text-sm text-base-content/70 truncate max-w-xs">
                            {project.description}
                          </div>
                        )}
                      </div>
                    </td>
                    <td>
                      <span className={`badge ${getStatusColor(project.status)} badge-sm`}>
                        {getStatusText(project.status)}
                      </span>
                    </td>
                    <td className="text-base-content/80">{formatDate(project.created_at)}</td>
                    <td className="text-base-content/80">{formatDate(project.updated_at)}</td>
                    <td className="text-right">
                      <div className="dropdown dropdown-end">
                        <button
                          tabIndex={0}
                          className="btn btn-ghost btn-sm btn-circle"
                          onClick={() => setDropdownOpen(dropdownOpen === project.project_id ? null : project.project_id)}
                        >
                          <MoreHorizontal className="w-4 h-4" />
                        </button>
                        <ul
                          tabIndex={0}
                          className={`dropdown-content menu bg-base-100 rounded-box z-[1] w-52 p-2 shadow-lg border border-base-300 ${
                            dropdownOpen === project.project_id ? '' : 'hidden'
                          }`}
                        >
                          <li>
                            <a href={`/project/${project.project_id}`} className="text-gray-300 hover:text-primary">
                              <Eye className="w-4 h-4" />
                              查看详情
                            </a>
                          </li>
                          <li>
                            <a href={`/project/${project.project_id}/edit`} className="text-gray-300 hover:text-warning">
                              <Edit className="w-4 h-4" />
                              编辑项目
                            </a>
                          </li>
                          <li>
                            <button
                              className="text-gray-300 hover:text-error"
                              onClick={() => handleDeleteProject(project.project_id, project.name)}
                            >
                              <Trash2 className="w-4 h-4" />
                              删除项目
                            </button>
                          </li>
                        </ul>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default ProjectsPage;
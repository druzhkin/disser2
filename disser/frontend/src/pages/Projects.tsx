import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { FolderOpen, Eye, Trash2, Search } from 'lucide-react';
import { formatCurrency, formatPercent } from '@/lib/utils';

export default function Projects() {
  const navigate = useNavigate();
  const { getSavedProjects, loadProject, deleteProject } = useProjectStore();
  const [searchTerm, setSearchTerm] = useState('');
  const [projects] = useState(getSavedProjects());

  const filteredProjects = projects.filter(project =>
    project.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleLoadProject = (projectId: string) => {
    loadProject(projectId);
    navigate('/project/results');
  };

  const handleDeleteProject = (projectId: string) => {
    if (confirm('Вы уверены, что хотите удалить этот проект?')) {
      deleteProject(projectId);
      window.location.reload(); // Simple refresh for demo
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Сохранённые проекты</h1>
        <Button asChild>
          <a href="/project/input">
            <FolderOpen className="mr-2 h-4 w-4" />
            Новый проект
          </a>
        </Button>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
        <Input
          placeholder="Поиск проектов..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="pl-10"
        />
      </div>

      {/* Projects Grid */}
      {filteredProjects.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <FolderOpen className="mx-auto h-12 w-12 text-gray-400 mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              Проекты не найдены
            </h3>
            <p className="text-gray-500 mb-4">
              {searchTerm ? 'Попробуйте изменить поисковый запрос' : 'Создайте свой первый проект'}
            </p>
            <Button asChild>
              <a href="/project/input">Создать проект</a>
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredProjects.map((project) => (
            <Card key={project.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <CardTitle className="text-lg">{project.name}</CardTitle>
                <p className="text-sm text-gray-500">
                  Создан: {new Date(project.date).toLocaleDateString('ru-RU')}
                </p>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-gray-500">NPV:</span>
                    <div className="font-semibold text-green-600">
                      {formatCurrency(project.npv)}
                    </div>
                  </div>
                  <div>
                    <span className="text-gray-500">IRR:</span>
                    <div className="font-semibold text-blue-600">
                      {formatPercent(project.irr)}
                    </div>
                  </div>
                </div>

                <div className="flex space-x-2 pt-2">
                  <Button
                    size="sm"
                    onClick={() => handleLoadProject(project.id)}
                    className="flex-1"
                  >
                    <Eye className="mr-1 h-3 w-3" />
                    Открыть
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleDeleteProject(project.id)}
                  >
                    <Trash2 className="h-3 w-3" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

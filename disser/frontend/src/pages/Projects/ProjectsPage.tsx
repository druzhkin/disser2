import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useProjectStore } from '../../app/store/projectStore';

interface SavedProject {
  id: string;
  name: string;
  date: string;
  irr: number;
  npv: number;
  data: any;
}

export default function ProjectsPage() {
  const [projects, setProjects] = useState<SavedProject[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const { setResult, setSite, setStructure, setPrices, setCosts, setCalendar, setFinance } = useProjectStore();

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = () => {
    try {
      const saved = localStorage.getItem('krt-projects');
      let projectsList: SavedProject[] = [];
      
      if (saved) {
        projectsList = JSON.parse(saved);
      }
      
      // Создаём демо-проект, если список пустой (реальные данные из Excel)
      if (projectsList.length === 0) {
        const demoProject: SavedProject = {
          id: 'demo-' + Date.now(),
          name: 'ДЕМО проект Excel (8.36 га, 35 000 м²/га)',
          date: new Date().toISOString(),
          npv: 0,     // Будет рассчитан backend
          irr: 0,     // Будет рассчитан backend
          data: {
            site: {
              name: 'ДЕМО проект Excel (8.36 га, 35 000 м²/га)',
              address: 'Москва',
              cadNumber: '77:04:0003006:DEMO',
              ownership: 'собственность',
              areaGa: 8.36,
              densityM2PerHa: 35000
            },
            structure: [
              { code: 'ЖИЛЬЕ', areaM2: 231661, notes: 'Жилая застройка (из Excel)' },
              { code: 'КОММЕРЦИЯ', areaM2: 462, notes: 'Коммерческие помещения' },
              { code: 'СОЦОБЪЕКТЫ', areaM2: 32260, notes: 'ДОУ + СОШ + Мед + Спорт (из Excel)' }
            ],
            prices: {
              resiPrice: 320000,
              aptsPrice: 290000,
              commPriceShell: 250000,
              parkingPricePerUnit: 2500000
            },
            costs: {
              designPctOfCapex: 5,          // 5% (в UI показывается как есть)
              techConnectRub: 100000000,
              smpHousingRubM2: 127000,
              smpCommRubM2: 140000,
              opexAnnualRub: 50000000,
              hardCostMln: 29500,
              softCostMln: 3000,
              infraCostMln: 5103,
              landCostMln: 2000,
            } as any,
            calendar: {
              preDevQuarters: 2,
              designQuarters: 2,
              constructionQuarters: 8,
              landscapingQuarters: 6
            },
            finance: {
              discountRateAnnual: 0.18,
              vatPct: 0,
              propertyTaxPct: 0,
              incomeTaxPct: 0
            }
          }
        };
        
        projectsList = [demoProject];
        localStorage.setItem('krt-projects', JSON.stringify(projectsList));
      }
      
      setProjects(projectsList);
    } catch (error) {
      console.error('Error loading projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const deleteProject = (id: string) => {
    if (confirm('Удалить проект?')) {
      const updated = projects.filter(p => p.id !== id);
      setProjects(updated);
      localStorage.setItem('krt-projects', JSON.stringify(updated));
    }
  };

  const loadProject = (project: SavedProject) => {
    console.log('📂 Загрузка проекта:', project);
    
    // Загружаем данные проекта в store для редактирования
    if (project.data?.site) {
      console.log('  ✓ site:', project.data.site);
      setSite(project.data.site);
    }
    
    if (project.data?.structure) {
      console.log('  ✓ structure:', project.data.structure);
      setStructure(project.data.structure);
    }
    
    if (project.data?.prices) {
      console.log('  ✓ prices:', project.data.prices);
      setPrices(project.data.prices);
    }
    
    if (project.data?.costs) {
      console.log('  ✓ costs:', project.data.costs);
      setCosts(project.data.costs);
    }
    
    if (project.data?.calendar) {
      console.log('  ✓ calendar:', project.data.calendar);
      setCalendar(project.data.calendar);
    }
    
    if (project.data?.finance) {
      console.log('  ✓ finance:', project.data.finance);
      setFinance(project.data.finance);
    }
    
    console.log('🚀 Перенаправление на wizard...');
    // Небольшая задержка для применения изменений в store
    setTimeout(() => navigate('/project/wizard'), 100);
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  const createDemoProject = () => {
    const demoProject: SavedProject = {
      id: 'demo-' + Date.now(),
      name: 'ДЕМО проект Excel (8.36 га, 35 000 м²/га)',
      date: new Date().toISOString(),
      npv: 27117000000,     // ~27.12 млрд ₽
      irr: 0.156,           // ~15.6%
      data: {
        site: {
          name: 'ДЕМО проект Excel (8.36 га, 35 000 м²/га)',
          address: 'Москва',
          cadNumber: '77:04:0003006:DEMO',
          ownership: 'собственность',
          areaGa: 8.36,
          densityM2PerHa: 35000
        },
        structure: [
          { code: 'ЖИЛЬЕ', areaM2: 231661, notes: 'Жилая застройка (из Excel)' },
          { code: 'КОММЕРЦИЯ', areaM2: 462, notes: 'Коммерческие помещения' },
          { code: 'СОЦОБЪЕКТЫ', areaM2: 32260, notes: 'ДОУ + СОШ + Мед + Спорт (из Excel)' }
        ],
        prices: {
          resiPrice: 320000,
          aptsPrice: 290000,
          commPriceShell: 250000,
          parkingPricePerUnit: 2500000
        },
            costs: {
              designPctOfCapex: 5,          // 5% (в UI показывается как есть)
              techConnectRub: 100000000,
              smpHousingRubM2: 127000,
              smpCommRubM2: 140000,
              opexAnnualRub: 50000000,
              hardCostMln: 29500,
              softCostMln: 3000,
              infraCostMln: 5103,
              landCostMln: 2000,
            } as any,
        calendar: {
          preDevQuarters: 2,
          designQuarters: 2,
          constructionQuarters: 8,
          landscapingQuarters: 6
        },
        finance: {
          discountRateAnnual: 0.18,
          vatPct: 0,
          propertyTaxPct: 0,
          incomeTaxPct: 0
        }
      }
    };
    
    const updated = [...projects, demoProject];
    setProjects(updated);
    localStorage.setItem('krt-projects', JSON.stringify(updated));
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Сохраненные проекты</h1>
        <div className="flex space-x-3">
          <button
            onClick={createDemoProject}
            className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors"
          >
            📋 Демо проект
          </button>
          <Link
            to="/project/input"
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Новый проект
          </Link>
        </div>
      </div>

      {projects.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <div className="text-gray-400 mb-4">
            <svg className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">Нет сохраненных проектов</h3>
          <p className="text-gray-500 mb-4">
            Создайте новый проект для начала расчетов
          </p>
          <Link
            to="/project/input"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700"
          >
            Создать проект
          </Link>
        </div>
      ) : (
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <ul className="divide-y divide-gray-200">
            {projects.map((project) => (
              <li key={project.id}>
                <div className="px-4 py-4 sm:px-6">
                  <div className="flex items-center justify-between">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center">
                        <p className="text-lg font-medium text-gray-900 truncate">
                          {project.name}
                        </p>
                        <span className="ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                          {new Date(project.date).toLocaleDateString('ru-RU')}
                        </span>
                      </div>
                      <div className="mt-2 flex items-center text-sm text-gray-500">
                        <span className="mr-4">NPV: {project.npv.toLocaleString('ru-RU')} ₽</span>
                        <span className="mr-4">IRR: {(project.irr * 100).toFixed(1)}%</span>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => loadProject(project)}
                        className="inline-flex items-center px-3 py-1 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                      >
                        Открыть
                      </button>
                      <button
                        onClick={() => deleteProject(project.id)}
                        className="inline-flex items-center px-3 py-1 border border-red-300 shadow-sm text-sm leading-4 font-medium rounded-md text-red-700 bg-white hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
                      >
                        Удалить
                      </button>
                    </div>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

import { useState } from 'react';
import { useProjectStore } from '../../../app/store/projectStore';
import { postOntologyAnalyze } from '../../../services/api';

export default function StepOntology() {
  const { project } = useProjectStore();
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [deficitIndex, setDeficitIndex] = useState<number | null>(null);
  const [details, setDetails] = useState<any[]>([]);

  const handleAnalyze = async () => {
    if (!project?.site) {
      alert('Сначала заполните данные участка');
      return;
    }

    setIsAnalyzing(true);
    try {
      const result = await postOntologyAnalyze(project.site);
      setDeficitIndex(result.deficitIndex);
      setDetails(result.details);
    } catch (error) {
      console.error('Ontology analysis failed:', error);
      alert('Ошибка анализа инфраструктуры');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Онтология и инфраструктура</h2>
        <p className="text-gray-600">
          Анализ обеспеченности территории социальной и транспортной инфраструктурой
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Онтология графа */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Граф онтологии</h3>

          <div className="bg-gray-100 p-8 rounded-lg text-center">
            <div className="text-gray-400 mb-4">
              <svg className="mx-auto h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <h4 className="text-lg font-medium text-gray-900 mb-2">Визуализация графа</h4>
            <p className="text-gray-500 text-sm">
              Здесь будет интерактивный граф онтологических отношений между объектами инфраструктуры
            </p>
          </div>

          <div className="text-sm text-gray-600">
            <p>• Узлы графа представляют объекты инфраструктуры</p>
            <p>• Ребра показывают взаимосвязи и весовые коэффициенты</p>
            <p>• Анализ позволяет определить комплексную обеспеченность территории</p>
          </div>
        </div>

        {/* Анализ дефицитов */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Анализ инфраструктурных дефицитов</h3>

          <div className="bg-white border rounded-lg p-4">
            <div className="flex items-center justify-between mb-4">
              <span className="text-sm font-medium text-gray-700">
                Координаты участка: {project?.site?.lat}, {project?.site?.lng}
              </span>
              <button
                onClick={handleAnalyze}
                disabled={isAnalyzing || !project?.site}
                className="px-4 py-2 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isAnalyzing ? 'Анализ...' : 'Проанализировать'}
              </button>
            </div>

            {deficitIndex !== null && (
              <div className="mb-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Инфраструктурный индекс:</span>
                  <span className={`text-lg font-bold ${
                    deficitIndex > 0.7 ? 'text-green-600' :
                    deficitIndex > 0.4 ? 'text-yellow-600' : 'text-red-600'
                  }`}>
                    {(deficitIndex * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                  <div
                    className={`h-2 rounded-full ${
                      deficitIndex > 0.7 ? 'bg-green-500' :
                      deficitIndex > 0.4 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${deficitIndex * 100}%` }}
                  />
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {deficitIndex > 0.7 ? 'Хорошая обеспеченность' :
                   deficitIndex > 0.4 ? 'Средняя обеспеченность' : 'Низкая обеспеченность'}
                </div>
              </div>
            )}

            {details.length > 0 && (
              <div className="space-y-2">
                <h4 className="font-medium text-gray-900">Детализация по объектам:</h4>
                {details.map((item, index) => (
                  <div key={index} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                    <span className="text-sm">{item.type}</span>
                    <div className="flex items-center space-x-2">
                      <span className={`text-xs px-2 py-1 rounded ${
                        item.verdict === 'ок' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                      }`}>
                        {item.verdict}
                      </span>
                      <span className="text-xs text-gray-500">
                        {item.distance}м, {item.coveragePct}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {!deficitIndex && !isAnalyzing && (
              <div className="text-center py-4 text-gray-500">
                Нажмите "Проанализировать" для оценки инфраструктурной обеспеченности участка
              </div>
            )}
          </div>

          <div className="text-sm text-gray-600">
            <p>• Анализ проводится на основе координат участка</p>
            <p>• Учитывается расстояние до ближайших объектов инфраструктуры</p>
            <p>• Индекс влияет на вес социальной эффективности в оптимизации</p>
          </div>
        </div>
      </div>
    </div>
  );
}

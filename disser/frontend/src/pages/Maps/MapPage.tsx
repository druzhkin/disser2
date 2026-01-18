import React, { useEffect } from 'react';
import { useProjectStore } from '../../app/store/projectStore';
import MapView from '../../components/maps/MapView';

export default function MapPage() {
  const { loadOntology, ontology, project } = useProjectStore();

  useEffect(() => {
    loadOntology();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Карта участка</h1>
        <button
          onClick={() => window.history.back()}
          className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
        >
          Назад
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Карта */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Интерактивная карта</h2>

            <div className="h-96 bg-gray-100 rounded-lg overflow-hidden">
              <MapView
                lat={project?.site?.lat}
                lng={project?.site?.lng}
                onChange={(lat, lng) => {
                  // TODO: обновить координаты участка
                  console.log('New coordinates:', lat, lng);
                }}
              />
            </div>

            <div className="mt-4 text-sm text-gray-600">
              <p>• Перетащите маркер для изменения положения участка</p>
              <p>• Используйте кнопки масштабирования для навигации</p>
              <p>• Координаты участка: {project?.site?.lat}, {project?.site?.lng}</p>
            </div>
          </div>
        </div>

        {/* Информация */}
        <div className="space-y-6">
          {/* Данные участка */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Данные участка</h3>

            {project?.site ? (
              <dl className="space-y-3">
                <div>
                  <dt className="text-sm font-medium text-gray-500">Название</dt>
                  <dd className="text-sm text-gray-900 mt-1">{project.site.name}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Адрес</dt>
                  <dd className="text-sm text-gray-900 mt-1">{project.site.address}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Кадастровый номер</dt>
                  <dd className="text-sm text-gray-900 mt-1 font-mono">{project.site.cadNumber}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Площадь</dt>
                  <dd className="text-sm text-gray-900 mt-1">{project.site.areaGa} га</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Плотность застройки</dt>
                  <dd className="text-sm text-gray-900 mt-1">{project.site.densityM2PerHa} м²/га</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Координаты</dt>
                  <dd className="text-sm text-gray-900 mt-1 font-mono">
                    {project.site.lat?.toFixed(6)}, {project.site.lng?.toFixed(6)}
                  </dd>
                </div>
              </dl>
            ) : (
              <p className="text-gray-500">Данные участка не загружены</p>
            )}
          </div>

          {/* Онтология */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Онтология инфраструктуры</h3>

            {ontology ? (
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">Узлов графа:</span>
                    <span className="text-sm font-medium">{ontology.nodes.length}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">Связей:</span>
                    <span className="text-sm font-medium">{ontology.edges.length}</span>
                  </div>
                </div>

                <div>
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Категории объектов:</h4>
                  <div className="flex flex-wrap gap-1">
                    {Array.from(new Set(ontology.nodes.map(n => n.group))).map(group => (
                      <span
                        key={group}
                        className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full"
                      >
                        {group}
                      </span>
                    ))}
                  </div>
                </div>

                <button
                  onClick={() => loadOntology()}
                  className="w-full px-3 py-2 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 transition-colors"
                >
                  Обновить граф
                </button>
              </div>
            ) : (
              <div className="text-center py-4">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto mb-2"></div>
                <p className="text-sm text-gray-500">Загрузка графа онтологии...</p>
              </div>
            )}
          </div>

          {/* Инфраструктурные объекты */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Ближайшая инфраструктура</h3>

            <div className="space-y-3">
              {[
                { type: 'Школа', distance: 450, status: 'ок' },
                { type: 'Детский сад', distance: 320, status: 'ок' },
                { type: 'Поликлиника', distance: 680, status: 'дефицит' },
                { type: 'Спортивный комплекс', distance: 1200, status: 'дефицит' },
                { type: 'Торговый центр', distance: 850, status: 'ок' },
              ].map((item, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded">
                  <div>
                    <div className="text-sm font-medium text-gray-900">{item.type}</div>
                    <div className="text-xs text-gray-500">{item.distance}м</div>
                  </div>
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    item.status === 'ок'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {item.status}
                  </span>
                </div>
              ))}
            </div>

            <div className="mt-4 pt-4 border-t border-gray-200">
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Инфраструктурный индекс:</span>
                <span className="text-lg font-bold text-green-600">78%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                <div className="bg-green-500 h-2 rounded-full" style={{ width: '78%' }} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

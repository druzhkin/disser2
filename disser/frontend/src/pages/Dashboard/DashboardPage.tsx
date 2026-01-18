import { useProjectStore } from '../../app/store/projectStore';
import { Link } from 'react-router-dom';

export default function DashboardPage() {
  const { result: lastResult } = useProjectStore();

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">КРТ Планирование</h1>
        <div className="flex space-x-4">
          <Link
            to="/project/input"
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Создать проект
          </Link>
          <Link
            to="/projects"
            className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700 transition-colors"
          >
            Открыть проекты
          </Link>
        </div>
      </div>

      {lastResult && lastResult.kpi && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Последний расчет</h2>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-green-50 p-4 rounded-lg">
              <div className="text-2xl font-bold text-green-600">
                {lastResult.kpi.npv ? lastResult.kpi.npv.toLocaleString('ru-RU') : '0'} ₽
              </div>
              <div className="text-sm text-gray-600">NPV</div>
            </div>

            <div className="bg-blue-50 p-4 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">
                {lastResult.kpi.irrAnnual ? (lastResult.kpi.irrAnnual * 100).toFixed(1) : '0.0'}%
              </div>
              <div className="text-sm text-gray-600">IRR</div>
            </div>

            <div className="bg-purple-50 p-4 rounded-lg">
              <div className="text-2xl font-bold text-purple-600">
                {lastResult.kpi.paybackQuarters || 0}
              </div>
              <div className="text-sm text-gray-600">Payback (кварталы)</div>
            </div>

            <div className="bg-orange-50 p-4 rounded-lg">
              <div className="text-2xl font-bold text-orange-600">
                {lastResult.kpi.roiPct ? lastResult.kpi.roiPct.toFixed(1) : '0.0'}%
              </div>
              <div className="text-sm text-gray-600">ROI</div>
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="font-medium mb-2">График свободного денежного потока</h3>
            {/* Используем существующий FCFChart */}
            <div className="h-48 bg-white rounded border flex items-center justify-center text-gray-500">
              График FCF (здесь будет компонент FCFChart)
            </div>
          </div>
        </div>
      )}

      {!lastResult && (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <div className="text-gray-400 mb-4">
            <svg className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">Нет расчетов</h3>
          <p className="text-gray-500 mb-4">
            Создайте новый проект или откройте демо-проект для просмотра результатов расчетов
          </p>
          <div className="flex space-x-3 justify-center">
            <Link
              to="/project/input"
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700"
            >
              Начать расчет
            </Link>
            <Link
              to="/projects"
              className="inline-flex items-center px-4 py-2 border border-blue-300 text-sm font-medium rounded-md text-blue-700 bg-blue-50 hover:bg-blue-100"
            >
              Открыть демо-проект
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}

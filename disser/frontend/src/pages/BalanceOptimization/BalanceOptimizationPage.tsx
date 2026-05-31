import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { api } from '@/api/client';

export default function BalanceOptimizationPage() {
  const [params, setParams] = useState({
    land_area_ga: 12.5,
    density: 2.5,
    population: 6250,
    non_residential_ratio: 0.15,
  });

  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleOptimize = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.balanceOptimize(params);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка оптимизации');
    } finally {
      setLoading(false);
    }
  };

  const handleExportExcel = async () => {
    try {
      const blob = await api.exportExcel(params);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `optimization_result_${Date.now()}.xlsx`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('Excel export failed:', err);
      alert('Ошибка экспорта Excel. Проверьте консоль.');
    }
  };

  const handleExportPDF = async () => {
    try {
      const blob = await api.exportPDF(params);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `optimization_result_${Date.now()}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('PDF export failed:', err);
      alert('Ошибка экспорта PDF. Проверьте консоль.');
    }
  };

  const calculateImprovement = (base: number, optimized: number): string => {
    if (base === 0) return '0.0';
    return (((optimized - base) / base) * 100).toFixed(1);
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">
          Оптимизация площадей (формулы 2.20-2.23)
        </h1>
      </div>

      {/* Форма ввода */}
      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Входные параметры</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <Label htmlFor="land_area_ga">Площадь участка (га)</Label>
            <Input
              id="land_area_ga"
              type="number"
              step="0.1"
              value={params.land_area_ga}
              onChange={(e) => setParams({ ...params, land_area_ga: parseFloat(e.target.value) })}
            />
          </div>
          <div>
            <Label htmlFor="density">Плотность застройки [1.0-5.0]</Label>
            <Input
              id="density"
              type="number"
              step="0.1"
              min="1.0"
              max="5.0"
              value={params.density}
              onChange={(e) => setParams({ ...params, density: parseFloat(e.target.value) })}
            />
          </div>
          <div>
            <Label htmlFor="population">Количество жителей</Label>
            <Input
              id="population"
              type="number"
              step="100"
              value={params.population}
              onChange={(e) => setParams({ ...params, population: parseInt(e.target.value) })}
            />
          </div>
          <div>
            <Label htmlFor="non_residential_ratio">Доля нежилой [0-0.5]</Label>
            <Input
              id="non_residential_ratio"
              type="number"
              step="0.01"
              min="0"
              max="0.5"
              value={params.non_residential_ratio}
              onChange={(e) => setParams({ ...params, non_residential_ratio: parseFloat(e.target.value) })}
            />
          </div>
        </div>
        <div className="mt-6">
          <Button
            onClick={handleOptimize}
            disabled={loading}
            className="w-full md:w-auto"
          >
            {loading ? 'Оптимизация...' : 'Запустить оптимизацию'}
          </Button>
        </div>
        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}
      </Card>

      {/* Результаты */}
      {result && (
        <>
          {/* Сравнение сценариев */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Сравнение сценариев</h2>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Показатель
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Базовый
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Оптимизированный
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Изменение
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  <tr className="bg-blue-50">
                    <td className="px-6 py-4 whitespace-nowrap font-medium">F_социальный</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.f_social.toFixed(4)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600 font-semibold">
                      {result.optimized_scenario.f_social.toFixed(4)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600 font-semibold">
                      +{result.improvement.percent.toFixed(1)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Образование (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.education.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.education.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{calculateImprovement(result.base_scenario.areas.education, result.optimized_scenario.areas.education)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Медицина (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.medical.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.medical.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{calculateImprovement(result.base_scenario.areas.medical, result.optimized_scenario.areas.medical)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Спорт (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.sport.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.sport.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{calculateImprovement(result.base_scenario.areas.sport, result.optimized_scenario.areas.sport)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Розница (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.retail.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.retail.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{calculateImprovement(result.base_scenario.areas.retail, result.optimized_scenario.areas.retail)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Работа (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.jobs.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.jobs.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{calculateImprovement(result.base_scenario.areas.jobs, result.optimized_scenario.areas.jobs)}%
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </Card>

          {/* График сходимости */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">График сходимости</h2>
            <div className="bg-gray-50 p-4 rounded-lg">
              <div className="h-64 flex items-end justify-around px-4">
                {result.iterations.map((step: any, idx: number) => {
                  const maxF = Math.max(...result.iterations.map((s: any) => s.f_social));
                  const height = (step.f_social / maxF) * 100;
                  return (
                    <div key={idx} className="flex flex-col items-center gap-2">
                      <div
                        className="w-2 bg-green-500 rounded-t transition-all hover:bg-green-600"
                        style={{ height: `${height}%`, minHeight: '4px' }}
                        title={`Итерация ${step.iteration}: ${step.f_social.toFixed(4)}`}
                      />
                      {idx % Math.ceil(result.iterations.length / 6) === 0 && (
                        <span className="text-xs text-gray-500">{step.iteration}</span>
                      )}
                    </div>
                  );
                })}
              </div>
              <p className="mt-4 text-sm text-gray-500 text-center">
                F_социальный по итерациям: {result.algorithm.total_iterations} итераций, сходимость {result.algorithm.convergence_achieved ? 'достигнута' : 'не достигнута'}
              </p>
            </div>
          </Card>

          {/* Информация об алгоритме */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Информация об алгоритме</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="font-medium mb-3 text-gray-900">Параметры</h3>
                <dl className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Итераций выполнено:</dt>
                    <dd className="font-medium text-gray-900">{result.algorithm.total_iterations}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Сходимость:</dt>
                    <dd className="font-medium">
                      {result.algorithm.convergence_achieved ? (
                        <span className="text-green-600">Достигнута</span>
                      ) : (
                        <span className="text-yellow-600">Не достигнута</span>
                      )}
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Улучшение F_соц:</dt>
                    <dd className="font-medium text-green-600">+{result.improvement.percent.toFixed(1)}%</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Использование земли:</dt>
                    <dd className="font-medium text-gray-900">
                      {result.base_scenario.land_use_percent.toFixed(1)}% → {result.optimized_scenario.land_use_percent.toFixed(1)}%
                    </dd>
                  </div>
                </dl>
              </div>
              <div>
                <h3 className="font-medium mb-3 text-gray-900">Ранги и коэффициенты (K_i = 1/R_i)</h3>
                <dl className="space-y-2 text-sm">
                  {Object.entries(result.algorithm.ranks).map(([key, rank]) => (
                    <div key={key} className="flex justify-between">
                      <dt className="text-gray-600 capitalize">{key}:</dt>
                      <dd className="font-medium text-gray-900">
                        R={rank}, K={result.algorithm.priority_coefficients[key].toFixed(3)}
                      </dd>
                    </div>
                  ))}
                </dl>
              </div>
            </div>
          </Card>

          {/* Кнопки экспорта */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Экспорт результатов</h2>
            <div className="flex flex-wrap gap-4">
              <Button onClick={handleExportExcel} variant="outline">
                Скачать Excel (.xlsx)
              </Button>
              <Button onClick={handleExportPDF} variant="outline">
                Скачать PDF (.pdf)
              </Button>
            </div>
            <p className="mt-4 text-sm text-gray-500">
              Экспорт включает: сравнение сценариев, график сходимости, информацию об алгоритме
            </p>
          </Card>
        </>
      )}

      {/* Пустое состояние */}
      {!result && !loading && (
        <Card className="p-12 text-center">
          <div className="text-gray-400 mb-4">
            <svg className="mx-auto h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">Готово к оптимизации</h3>
          <p className="text-gray-500">
            Введите параметры и нажмите "Запустить оптимизацию"
          </p>
        </Card>
      )}
    </div>
  );
}


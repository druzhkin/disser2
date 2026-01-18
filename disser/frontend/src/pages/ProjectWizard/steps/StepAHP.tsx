import React, { useState } from 'react';
import { useProjectStore } from '../../../app/store/projectStore';
import { AHPWeights } from '../../../services/contracts';
import { postAHPAnalyze } from '../../../services/api';

export default function StepAHP() {
  const { project, setAHP } = useProjectStore();
  const [ahpWeights, setAHPWeights] = useState<AHPWeights>(project?.ahp || {
    accessibility: 0.2,
    ecology: 0.2,
    transport: 0.2,
    socialInfra: 0.2,
    economics: 0.2,
  });
  const [siteIndex, setSiteIndex] = useState<number | null>(null);
  const [isCalculating, setIsCalculating] = useState(false);

  const updateWeight = (field: keyof AHPWeights, value: number) => {
    const updated = { ...ahpWeights, [field]: value };
    // Нормализация весов
    const total = Object.values(updated).reduce((sum, w) => sum + w, 0);
    const normalized = Object.fromEntries(
      Object.entries(updated).map(([k, v]) => [k, v / total])
    ) as AHPWeights;
    setAHPWeights(normalized);
    setAHP(normalized);
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setIsCalculating(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('method', 'csv');

      const result = await postAHPAnalyze(formData);
      setSiteIndex(result.siteIndex);
      console.log('AHP result:', result);
    } catch (error) {
      console.error('AHP analysis failed:', error);
      alert('Ошибка анализа CSV файла');
    } finally {
      setIsCalculating(false);
    }
  };

  const totalWeight = Object.values(ahpWeights).reduce((sum, w) => sum + w, 0);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Метод анализа иерархий (МАИ)</h2>
        <p className="text-gray-600">
          Определите веса критериев оценки участка или загрузите парные сравнения из CSV
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Ручной ввод весов */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Ручной ввод весов</h3>

          <div className="space-y-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Транспортная доступность
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={ahpWeights.accessibility}
                onChange={(e) => updateWeight('accessibility', Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Экологическая обстановка
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={ahpWeights.ecology}
                onChange={(e) => updateWeight('ecology', Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Транспортная инфраструктура
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={ahpWeights.transport}
                onChange={(e) => updateWeight('transport', Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Социальная инфраструктура
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={ahpWeights.socialInfra}
                onChange={(e) => updateWeight('socialInfra', Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Экономическая эффективность
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={ahpWeights.economics}
                onChange={(e) => updateWeight('economics', Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div className="text-sm text-gray-600">
            Сумма весов: {(totalWeight * 100).toFixed(1)}%
            {Math.abs(totalWeight - 1) > 0.01 && (
              <span className="text-red-600 ml-2">⚠️ Должна быть 100%</span>
            )}
          </div>
        </div>

        {/* CSV загрузка */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Загрузка из CSV</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Файл с парными сравнениями
            </label>
            <input
              type="file"
              accept=".csv"
              onChange={handleFileUpload}
              disabled={isCalculating}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              CSV файл с матрицей парных сравнений критериев
            </p>
          </div>

          {isCalculating && (
            <div className="flex items-center text-blue-600">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600 mr-2"></div>
              Анализ данных...
            </div>
          )}

          {siteIndex !== null && (
            <div className="p-4 bg-green-50 rounded-lg">
              <h4 className="font-medium text-green-900 mb-2">Результат анализа</h4>
              <div className="text-green-800">
                <div className="text-2xl font-bold">{(siteIndex * 100).toFixed(1)}%</div>
                <div className="text-sm">Интегральный индекс участка</div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Визуализация весов */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h3 className="font-medium mb-3">Распределение весов критериев</h3>
        <div className="space-y-2">
          {Object.entries(ahpWeights).map(([key, weight]) => {
            const labels = {
              accessibility: 'Транспортная доступность',
              ecology: 'Экологическая обстановка',
              transport: 'Транспортная инфраструктура',
              socialInfra: 'Социальная инфраструктура',
              economics: 'Экономическая эффективность',
            };
            return (
              <div key={key} className="flex items-center justify-between">
                <span className="text-sm w-48">{labels[key as keyof typeof labels]}</span>
                <div className="flex-1 mx-4">
                  <div className="w-full h-2 bg-gray-200 rounded">
                    <div
                      className="h-full bg-blue-500 rounded"
                      style={{ width: `${weight * 100}%` }}
                    />
                  </div>
                </div>
                <span className="text-sm font-medium w-12 text-right">
                  {(weight * 100).toFixed(1)}%
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/**
 * Редактор оценки окружения участка КРТ.
 *
 * Позволяет пользователю отмечать наличие социальных объектов в разных зонах удаленности.
 * Использует дефолтные значения из таблицы.
 */

import React, { useState, useEffect } from 'react';

interface CategoryWeights {
  education: number;
  medical: number;
  sport: number;
  retail: number;
  jobs: number;
}

interface Availability {
  education: boolean;
  medical: boolean;
  sport: boolean;
  retail: boolean;
  jobs: boolean;
}

interface Zone {
  name: string;
  weight: number;
  score: number;
  categories: CategoryWeights;
  availability: Availability;
  weighted_score?: number;
}

interface SurroundingsData {
  surrounding_weight: number;
  positive_weight: number;
  zones: {
    '5min': Zone;
    '10min': Zone;
    '15min': Zone;
  };
  total_score: number;
  availability_summary: {
    '5min': Availability;
    '10min': Availability;
    '15min': Availability;
  };
}

const CATEGORY_LABELS: Record<keyof Availability, string> = {
  education: 'Образование',
  medical: 'Медицина',
  sport: 'Спорт',
  retail: 'Торговля',
  jobs: 'Рабочие места',
};

const ZONE_LABELS: Record<string, string> = {
  '5min': 'До 5 минут пешей доступности',
  '10min': 'До 10 минут пешей доступности',
  '15min': 'Более 15 минут пешей доступности',
};

const SiteSurroundingsEditor: React.FC = () => {
  const [surroundings, setSurroundings] = useState<SurroundingsData | null>(null);
  const [loading, setLoading] = useState(true);

  // Загрузить дефолтные значения при монтировании
  useEffect(() => {
    fetchDefaultSurroundings();
  }, []);

  const fetchDefaultSurroundings = async () => {
    try {
      const response = await fetch('/api/site/surroundings/default');
      const data = await response.json();
      setSurroundings(data);
    } catch (error) {
      console.error('Failed to fetch default surroundings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAvailabilityChange = async (
    zone: string,
    category: keyof Availability,
    checked: boolean
  ) => {
    if (!surroundings) return;

    // Обновить локально
    const updatedSurroundings = { ...surroundings };
    updatedSurroundings.zones[zone as keyof typeof updatedSurroundings.zones].availability[category] = checked;

    // Пересчитать балл
    try {
      const response = await fetch('/api/site/surroundings/calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updatedSurroundings),
      });
      const recalculated = await response.json();
      setSurroundings(recalculated);
    } catch (error) {
      console.error('Failed to recalculate surroundings:', error);
    }
  };

  const resetToDefaults = () => {
    fetchDefaultSurroundings();
  };

  if (loading) {
    return <div className="p-4">Загрузка...</div>;
  }

  if (!surroundings) {
    return <div className="p-4 text-red-600">Ошибка загрузки данных</div>;
  }

  return (
    <div className="p-6 bg-white rounded-lg shadow">
      {/* Заголовок */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">
            Оценка окружения участка
          </h2>
          <p className="text-sm text-gray-600 mt-1">
            Отметьте наличие социальных объектов в зонах удаленности
          </p>
        </div>
        <button
          onClick={resetToDefaults}
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition"
        >
          Сбросить к значениям по умолчанию
        </button>
      </div>

      {/* Общий балл */}
      <div className="mb-6 p-4 bg-blue-50 rounded-lg">
        <div className="text-sm text-gray-600">Общий балл окружения</div>
        <div className="text-3xl font-bold text-blue-600">
          {surroundings.total_score.toFixed(2)}
        </div>
      </div>

      {/* Таблица зон */}
      <div className="overflow-x-auto">
        <table className="w-full border-collapse">
          <thead>
            <tr className="bg-gray-100">
              <th className="border border-gray-300 px-4 py-2 text-left">
                Параметр ЗУ
              </th>
              <th className="border border-gray-300 px-4 py-2 text-center">
                Вес
              </th>
              <th className="border border-gray-300 px-4 py-2 text-center">
                Балл оценки
              </th>
              <th className="border border-gray-300 px-4 py-2 text-center">
                Отметка о наличии
              </th>
            </tr>
          </thead>
          <tbody>
            {/* Окружение */}
            <tr className="bg-blue-100">
              <td className="border border-gray-300 px-4 py-2 font-semibold">
                Окружение
              </td>
              <td className="border border-gray-300 px-4 py-2 text-center">
                {surroundings.surrounding_weight}
              </td>
              <td className="border border-gray-300 px-4 py-2 text-center">
                -
              </td>
              <td className="border border-gray-300 px-4 py-2 text-center">
                -
              </td>
            </tr>

            {/* Позитивное */}
            <tr>
              <td className="border border-gray-300 px-4 py-2 pl-8">
                Позитивное
              </td>
              <td className="border border-gray-300 px-4 py-2 text-center">
                {surroundings.positive_weight}
              </td>
              <td className="border border-gray-300 px-4 py-2 text-center">
                -
              </td>
              <td className="border border-gray-300 px-4 py-2 text-center">
                -
              </td>
            </tr>

            {/* Зоны удаленности */}
            {Object.entries(surroundings.zones).map(([zoneKey, zone]) => (
              <React.Fragment key={zoneKey}>
                {/* Заголовок зоны */}
                <tr className="bg-blue-50">
                  <td className="border border-gray-300 px-4 py-2 pl-12 font-semibold">
                    {zone.name}
                  </td>
                  <td className="border border-gray-300 px-4 py-2 text-center font-semibold">
                    {zone.weight}
                  </td>
                  <td className="border border-gray-300 px-4 py-2 text-center font-semibold">
                    {zone.score}
                  </td>
                  <td className="border border-gray-300 px-4 py-2 text-center">
                    -
                  </td>
                </tr>

                {/* Категории */}
                {Object.entries(zone.categories).map(([categoryKey, categoryWeight]) => (
                  <tr key={`${zoneKey}-${categoryKey}`}>
                    <td className="border border-gray-300 px-4 py-2 pl-16">
                      {CATEGORY_LABELS[categoryKey as keyof Availability]}
                    </td>
                    <td className="border border-gray-300 px-4 py-2 text-center">
                      {categoryWeight}
                    </td>
                    <td className="border border-gray-300 px-4 py-2 text-center">
                      {zone.availability[categoryKey as keyof Availability]
                        ? categoryWeight.toFixed(1)
                        : '-'}
                    </td>
                    <td className="border border-gray-300 px-4 py-2 text-center">
                      <input
                        type="checkbox"
                        checked={zone.availability[categoryKey as keyof Availability]}
                        onChange={(e) =>
                          handleAvailabilityChange(
                            zoneKey,
                            categoryKey as keyof Availability,
                            e.target.checked
                          )
                        }
                        className="w-5 h-5 cursor-pointer"
                      />
                    </td>
                  </tr>
                ))}
              </React.Fragment>
            ))}
          </tbody>
        </table>
      </div>

      {/* Примечание */}
      <div className="mt-4 p-3 bg-gray-50 rounded text-sm text-gray-600">
        <strong>Примечание:</strong> Значения по умолчанию соответствуют типовой
        структуре окружения участка КРТ. Отметьте галочками объекты, которые
        реально присутствуют в окружении вашего участка.
      </div>
    </div>
  );
};

export default SiteSurroundingsEditor;


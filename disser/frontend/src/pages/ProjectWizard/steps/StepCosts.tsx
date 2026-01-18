import { useProjectStore } from '../../../app/store/projectStore';
import { CostsConfig } from '../../../services/contracts';

export default function StepCosts() {
  const { project, setCosts } = useProjectStore();

  // Дефолтные значения из финмодели и нормативов КРТ
  const costs = project?.costs || {
    designPctOfCapex: 0.05,           // 5% - проектирование
    techConnectRub: 100000000,        // 100 млн ₽ - тех. подключения
    smpHousingRubM2: 160000,          // 160 тыс ₽/м² - СМР жилья
    smpCommRubM2: 140000,             // 140 тыс ₽/м² - СМР коммерции
    opexAnnualRub: 50000000,          // 50 млн ₽/год - операционные расходы
  };

  const updateCost = (field: keyof CostsConfig, value: number) => {
    const updated = { ...costs, [field]: value };
    setCosts(updated);
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Затраты и сметы</h2>
        <p className="text-gray-600">
          Определите капитальные и операционные затраты проекта
        </p>
      </div>

      {/* Информационный блок */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start space-x-2">
          <span className="text-blue-600 text-xl">ℹ️</span>
          <div>
            <h3 className="font-medium text-blue-900 mb-1">Удельные значения из финмодели</h3>
            <p className="text-sm text-blue-700">
              Поля заполнены типовыми нормативными значениями. Вы можете их редактировать в соответствии с вашим проектом.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">CAPEX</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Проектирование, % от CAPEX
            </label>
            <input
              type="number"
              step="0.01"
              value={costs.designPctOfCapex || 0}
              onChange={(e) => updateCost('designPctOfCapex', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Тех. подключения, руб
            </label>
            <input
              type="number"
              value={costs.techConnectRub || 0}
              onChange={(e) => updateCost('techConnectRub', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              СМР жилье, руб/м²
            </label>
            <input
              type="number"
              value={costs.smpHousingRubM2 || 0}
              onChange={(e) => updateCost('smpHousingRubM2', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              СМР коммерция, руб/м²
            </label>
            <input
              type="number"
              value={costs.smpCommRubM2 || 0}
              onChange={(e) => updateCost('smpCommRubM2', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">OPEX</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Годовые операционные расходы, руб/год
            </label>
            <input
              type="number"
              value={costs.opexAnnualRub || 0}
              onChange={(e) => updateCost('opexAnnualRub', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="mt-8 p-4 bg-gray-50 rounded-lg">
            <h4 className="font-medium text-gray-900 mb-2">Расчетная структура CAPEX</h4>
            <div className="text-sm text-gray-600 space-y-1">
              <div>Проектирование: {((costs.designPctOfCapex || 0) * 100).toFixed(1)}%</div>
              <div>Строительство: {((1 - (costs.designPctOfCapex || 0)) * 100).toFixed(1)}%</div>
              <div>Тех. подключения: {(costs.techConnectRub || 0).toLocaleString()} ₽</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

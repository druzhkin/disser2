import { useProjectStore } from '../../../app/store/projectStore';
import { FinanceConfig } from '../../../services/contracts';

export default function StepFinance() {
  const { project, setFinance } = useProjectStore();

  const finance = project?.finance || {
    vatPct: 0.2,
    propertyTaxPct: 0.02,
    incomeTaxPct: 0.2,
    discountRateAnnual: 0.12,
  };

  const updateFinance = (field: keyof FinanceConfig, value: number) => {
    const updated = { ...finance, [field]: value };
    setFinance(updated);
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Финансовые настройки</h2>
        <p className="text-gray-600">
          Определите налоговые ставки и параметры дисконтирования
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Налоговые ставки</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              НДС, %
            </label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="100"
              value={(finance.vatPct * 100).toFixed(2)}
              onChange={(e) => updateFinance('vatPct', Number(e.target.value) / 100)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              Текущее значение: {(finance.vatPct * 100).toFixed(2)}%
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Налог на имущество, %
            </label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="10"
              value={(finance.propertyTaxPct * 100).toFixed(2)}
              onChange={(e) => updateFinance('propertyTaxPct', Number(e.target.value) / 100)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              Текущее значение: {(finance.propertyTaxPct * 100).toFixed(2)}%
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Налог на прибыль, %
            </label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="50"
              value={(finance.incomeTaxPct * 100).toFixed(2)}
              onChange={(e) => updateFinance('incomeTaxPct', Number(e.target.value) / 100)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              Текущее значение: {(finance.incomeTaxPct * 100).toFixed(2)}%
            </p>
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Параметры оценки</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Ставка дисконтирования (WACC), % годовых
            </label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="50"
              value={(finance.discountRateAnnual * 100).toFixed(2)}
              onChange={(e) => updateFinance('discountRateAnnual', Number(e.target.value) / 100)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              Текущее значение: {(finance.discountRateAnnual * 100).toFixed(2)}% годовых
            </p>
            <p className="text-xs text-blue-600 mt-1">
              Влияет на расчет NPV - чем выше ставка, тем ниже текущая стоимость будущих доходов
            </p>
          </div>

          <div className="mt-6 p-4 bg-blue-50 rounded-lg">
            <h4 className="font-medium text-blue-900 mb-2">Сводка настроек</h4>
            <div className="text-sm text-blue-800 space-y-1">
              <div>НДС: {(finance.vatPct * 100).toFixed(1)}%</div>
              <div>Налог на имущество: {(finance.propertyTaxPct * 100).toFixed(2)}%</div>
              <div>Налог на прибыль: {(finance.incomeTaxPct * 100).toFixed(1)}%</div>
              <div>WACC: {(finance.discountRateAnnual * 100).toFixed(1)}%</div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-gray-50 p-4 rounded-lg">
        <h3 className="font-medium text-gray-900 mb-2">Рекомендуемые значения</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <h4 className="font-medium text-gray-700">Для жилой недвижимости:</h4>
            <ul className="text-gray-600 mt-1 space-y-1">
              <li>• WACC: 10-15%</li>
              <li>• Налог на имущество: 1.5-2.2%</li>
              <li>• Налог на прибыль: 20%</li>
            </ul>
          </div>
          <div>
            <h4 className="font-medium text-gray-700">Для коммерческой недвижимости:</h4>
            <ul className="text-gray-600 mt-1 space-y-1">
              <li>• WACC: 12-18%</li>
              <li>• Налог на имущество: 2.0-2.5%</li>
              <li>• Налог на прибыль: 20%</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}

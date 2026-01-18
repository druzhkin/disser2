import { useProjectStore } from '../../../app/store/projectStore';
import { PricesConfig } from '../../../services/contracts';

export default function StepPrices() {
  const { project, setPrices } = useProjectStore();

  // Дефолтные значения из финмодели (типовые цены для КРТ)
  const prices = project?.prices || {
    resiPrice: 320000,             // 320 тыс ₽/м² - жилье (из финмодели)
    aptsPrice: 290000,             // 290 тыс ₽/м² - апартаменты
    commPriceShell: 250000,        // 250 тыс ₽/м² - коммерция shell
    commPriceFinish: 350000,       // 350 тыс ₽/м² - коммерция с отделкой
    parkingPricePerUnit: 2500000,  // 2.5 млн ₽ - парковочное место
    discountResi: 0,
    discountApts: 0,
    discountComm: 0,
  };

  const updatePrice = (field: keyof PricesConfig, value: number) => {
    const updated = { ...prices, [field]: value };
    setPrices(updated);
  };

  const effectiveResiPrice = prices.resiPrice * (1 - (prices.discountResi || 0) / 100);
  const effectiveAptsPrice = prices.aptsPrice * (1 - (prices.discountApts || 0) / 100);
  const effectiveCommPrice = prices.commPriceShell * (1 - (prices.discountComm || 0) / 100);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Цены и дисконты</h2>
        <p className="text-gray-600">
          Установите цены реализации и скидки на различные типы недвижимости
        </p>
      </div>

      {/* Информационный блок */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start space-x-2">
          <span className="text-blue-600 text-xl">ℹ️</span>
          <div>
            <h3 className="font-medium text-blue-900 mb-1">Типовые цены для КРТ проектов</h3>
            <p className="text-sm text-blue-700">
              Указаны средние рыночные цены. Вы можете их редактировать в соответствии с локацией и типом вашего проекта.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Цены реализации */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Цены реализации</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Жилье, руб/м²
            </label>
            <input
              type="number"
              value={prices.resiPrice}
              onChange={(e) => updatePrice('resiPrice', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Апартаменты, руб/м²
            </label>
            <input
              type="number"
              value={prices.aptsPrice}
              onChange={(e) => updatePrice('aptsPrice', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Коммерция (shell), руб/м²
            </label>
            <input
              type="number"
              value={prices.commPriceShell}
              onChange={(e) => updatePrice('commPriceShell', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Коммерция (finished), руб/м²
            </label>
            <input
              type="number"
              value={prices.commPriceFinish || 0}
              onChange={(e) => updatePrice('commPriceFinish', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Парковка, руб/место
            </label>
            <input
              type="number"
              value={prices.parkingPricePerUnit || 0}
              onChange={(e) => updatePrice('parkingPricePerUnit', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        {/* Скидки */}
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Скидки, %</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Скидка на жилье
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={prices.discountResi || 0}
              onChange={(e) => updatePrice('discountResi', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <div className="text-sm text-gray-600 mt-1">
              Эффективная цена: {effectiveResiPrice.toLocaleString()} ₽/м²
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Скидка на апартаменты
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={prices.discountApts || 0}
              onChange={(e) => updatePrice('discountApts', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <div className="text-sm text-gray-600 mt-1">
              Эффективная цена: {effectiveAptsPrice.toLocaleString()} ₽/м²
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Скидка на коммерцию
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={prices.discountComm || 0}
              onChange={(e) => updatePrice('discountComm', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <div className="text-sm text-gray-600 mt-1">
              Эффективная цена: {effectiveCommPrice.toLocaleString()} ₽/м²
            </div>
          </div>
        </div>
      </div>

      {/* Мини-график */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h3 className="font-medium mb-3">Эффективные цены</h3>
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-sm">Жилье:</span>
            <div className="flex items-center space-x-2">
              <div className="w-24 h-2 bg-gray-200 rounded">
                <div
                  className="h-full bg-green-500 rounded"
                  style={{ width: `${Math.max(10, (effectiveResiPrice / prices.resiPrice) * 100)}%` }}
                />
              </div>
              <span className="text-sm font-medium w-20 text-right">
                {effectiveResiPrice.toLocaleString()} ₽
              </span>
            </div>
          </div>

          <div className="flex justify-between items-center">
            <span className="text-sm">Апартаменты:</span>
            <div className="flex items-center space-x-2">
              <div className="w-24 h-2 bg-gray-200 rounded">
                <div
                  className="h-full bg-blue-500 rounded"
                  style={{ width: `${Math.max(10, (effectiveAptsPrice / (prices.aptsPrice || 1)) * 100)}%` }}
                />
              </div>
              <span className="text-sm font-medium w-20 text-right">
                {effectiveAptsPrice.toLocaleString()} ₽
              </span>
            </div>
          </div>

          <div className="flex justify-between items-center">
            <span className="text-sm">Коммерция:</span>
            <div className="flex items-center space-x-2">
              <div className="w-24 h-2 bg-gray-200 rounded">
                <div
                  className="h-full bg-orange-500 rounded"
                  style={{ width: `${Math.max(10, (effectiveCommPrice / prices.commPriceShell) * 100)}%` }}
                />
              </div>
              <span className="text-sm font-medium w-20 text-right">
                {effectiveCommPrice.toLocaleString()} ₽
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

import { useProjectStore } from '../../app/store/projectStore';
import { useEffect } from 'react';

export default function ResultsPage() {
  // Добавляем стили для печати PDF
  useEffect(() => {
    const style = document.createElement('style');
    style.textContent = `
      @media print {
        @page {
          size: A4;
          margin: 15mm;
        }
        body {
          print-color-adjust: exact;
          -webkit-print-color-adjust: exact;
        }
        .no-print {
          display: none !important;
        }
        .print-break-before {
          page-break-before: always;
        }
        .print-break-inside-avoid {
          page-break-inside: avoid;
        }
        /* Скрыть кнопки и навигацию */
        button, nav, header, .bg-gradient-to-r {
          display: none !important;
        }
        /* Показать только контент */
        .print-content {
          display: block !important;
        }
        /* Убрать тени и градиенты */
        .shadow, .shadow-lg, .shadow-md {
          box-shadow: none !important;
        }
        /* Сделать фон белым */
        .bg-blue-50, .bg-green-50, .bg-gray-50, .bg-indigo-50 {
          background-color: white !important;
        }
        /* Сохранить границы таблиц */
        table {
          border-collapse: collapse;
        }
        table, th, td {
          border: 1px solid #000 !important;
        }
      }
    `;
    document.head.appendChild(style);
    return () => {
      document.head.removeChild(style);
    };
  }, []);
  const { result, project } = useProjectStore();

  if (!result) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-gray-400 text-6xl mb-4">📊</div>
          <h2 className="text-2xl font-bold text-gray-700 mb-2">Расчет еще не выполнен</h2>
          <p className="text-gray-500 mb-4">Заполните данные проекта и нажмите "Рассчитать"</p>
          <a
            href="/project/wizard"
            className="inline-block bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Перейти к расчету
          </a>
        </div>
      </div>
    );
  }

  const { kpi, aggregates } = result;
  const irr = kpi.irrAnnual;
  const npv = kpi.npv;
  const delta_infra = aggregates?.delta_infra ?? 0;
  const delta_housing = aggregates?.delta_housing ?? 0;

  // Данные ДО оптимизации (из backend или расчёт)
  const before = result.before || {
    tep: { gfa_total: 95000, residential_area: 66500, infrastructure_area: 19000, infrastructure_coefficient: 0.2 },
    revenue: project.structure?.reduce((sum, block) => sum + (block.areaM2 || 0), 0) * (project.prices?.resiPrice || 320000),
    capex_total: ((project.costs as any)?.hardCostMln || 14500) * 1_000_000 + ((project.costs as any)?.infraCostMln || 2200) * 1_000_000,
    capex_infra: ((project.costs as any)?.infraCostMln || 2200) * 1_000_000,
    npv: 10700000000,
    irr: 0.15,
  };

  // Данные ПОСЛЕ оптимизации (из backend)
  const after = result.after || {
    tep: {
      gfa_total: before.tep.gfa_total,
      residential_area: before.tep.residential_area * (1 + delta_housing / 100),
      infrastructure_area: before.tep.infrastructure_area * (1 + delta_infra / 100),
      infrastructure_coefficient: before.tep.infrastructure_coefficient * (1 + delta_infra / 100),
    },
    revenue: aggregates?.revenue_total || before.revenue,
    capex_total: aggregates?.capex_total || before.capex_total,
    capex_infra: before.capex_infra * (1 + delta_infra / 100),
    npv: npv,
    irr: irr,
  };

  // Удобные алиасы
  const totalAreaBefore = before.tep.gfa_total;
  const totalAreaAfter = after.tep.gfa_total;
  const revenueBefore = before.revenue;
  const revenueAfter = after.revenue;
  const capexBefore = before.capex_total;
  const capexAfter = after.capex_total;
  const profitBefore = before.npv;
  const profitAfter = after.npv;
  const infraAreaBefore = before.tep.infrastructure_area;
  const infraAreaAfter = after.tep.infrastructure_area;
  const infraCoeffBefore = before.tep.infrastructure_coefficient;
  const infraCoeffAfter = after.tep.infrastructure_coefficient;
  const housingAreaBefore = before.tep.residential_area;
  const housingAreaAfter = after.tep.residential_area;
  const avgPriceBefore = project.prices?.resiPrice || 320000;  // Цена за м²

  // Изменения в процентах
  const revenueChange = ((revenueAfter - revenueBefore) / revenueBefore * 100);
  const capexChange = ((capexAfter - capexBefore) / capexBefore * 100);
  const profitChange = ((profitAfter - profitBefore) / profitBefore * 100);
  const areaChange = 0; // площадь застройки не меняется

  // Функция для цветового кодирования
  const getChangeColor = (value: number, inverse = false) => {
    if (Math.abs(value) < 0.1) return 'text-gray-500';
    if (inverse) {
      return value > 0 ? 'text-red-600' : 'text-green-600';
    }
    return value > 0 ? 'text-green-600' : 'text-red-600';
  };

  const getChangeBadge = (value: number, inverse = false) => {
    if (Math.abs(value) < 0.1) return 'bg-gray-100 text-gray-700';
    if (inverse) {
      return value > 0 ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700';
    }
    return value > 0 ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Результаты расчета</h1>
          <p className="text-gray-600">Финансовый анализ проекта комплексного развития территории</p>
        </div>

        {/* Карточка "Итог оптимизации" */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-700 rounded-xl shadow-2xl p-6 mb-8 text-white">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h2 className="text-2xl font-bold mb-2">📈 Итог оптимизации проекта</h2>
          <p className="text-blue-100 text-sm mb-4">
            {delta_infra === 0 ? (
              <>
                Финансовая модель рассчитана. Для оптимизации площадей по формулам 2.20-2.23 нажмите кнопку
                <strong> "Оптимизировать площади"</strong> ниже.
              </>
            ) : (
              <>
                Оптимизация {delta_infra > 0 ? 'повысила' : 'сохранила'} инфраструктурную нагрузку на <strong>{Math.abs(delta_infra).toFixed(1)}%</strong>,
                {irr > 0.12 ? ' сохранив' : ' но снизив'} финансовую эффективность проекта
                (IRR = <strong>{(irr * 100).toFixed(1)}%</strong> {irr > 0.12 ? '>' : '<'} 12%).
              </>
            )}
          </p>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div
                  className="bg-white/10 backdrop-blur rounded-lg p-3 cursor-help"
                  title="IRR (Internal Rate of Return) — внутренняя норма доходности проекта. Показывает годовую доходность инвестиций. Пороговое значение 12% — минимально приемлемая доходность для инвестора."
                >
                  <div className="text-xs text-blue-200 mb-1">IRR</div>
                  <div className="text-2xl font-bold">{(irr * 100).toFixed(1)}%</div>
                  <div className="text-xs text-blue-200 mt-1">{irr > 0.12 ? '✓ Выше порога' : '⚠ Ниже порога'}</div>
                </div>
                <div
                  className="bg-white/10 backdrop-blur rounded-lg p-3 cursor-help"
                  title="NPV (Net Present Value) — чистая приведённая стоимость проекта. Показывает прибыль с учётом дисконтирования денежных потоков. Положительное значение означает, что проект создаёт стоимость для инвестора."
                >
                  <div className="text-xs text-blue-200 mb-1">NPV</div>
                  <div className="text-2xl font-bold">{(npv / 1_000_000_000).toFixed(1)}B ₽</div>
                  <div className="text-xs text-blue-200 mt-1">{npv > 0 ? '✓ Прибыльный' : '⚠ Убыточный'}</div>
                </div>
                <div
                  className="bg-white/10 backdrop-blur rounded-lg p-3 cursor-help"
                  title="Δ Инфраструктура показывает изменение инфраструктурной нагрузки. Положительное значение означает необходимость увеличения инфраструктурных объектов (школы, сады, поликлиники) для обеспечения комфортной городской среды."
                >
                  <div className="text-xs text-blue-200 mb-1">Δ Инфраструктура</div>
                  <div className="text-2xl font-bold">{delta_infra > 0 ? '+' : ''}{delta_infra.toFixed(1)}%</div>
                  <div className="text-xs text-blue-200 mt-1">{delta_infra > 0 ? '↗ Рост нагрузки' : '✓ Норма'}</div>
                </div>
                <div
                  className="bg-white/10 backdrop-blur rounded-lg p-3 cursor-help"
                  title="Δ Жильё показывает изменение жилой площади относительно нормативов. Отрицательное или нулевое значение означает соответствие нормативам обеспеченности жильём, положительное — превышение плотности застройки."
                >
                  <div className="text-xs text-blue-200 mb-1">Δ Жильё</div>
                  <div className="text-2xl font-bold">{delta_housing > 0 ? '+' : ''}{delta_housing.toFixed(1)}%</div>
                  <div className="text-xs text-blue-200 mt-1">{delta_housing <= 0 ? '✓ В норме' : '⚠ Превышение'}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Блок сравнения ДО / ПОСЛЕ с визуализацией */}
        <div className="bg-white rounded-xl shadow-xl p-8 mb-8">
          <h2 className="text-2xl font-bold mb-6 text-gray-900 flex items-center">
            <span className="text-blue-600 mr-3">⚖️</span>
            Сравнение: ДО оптимизации → ПОСЛЕ оптимизации
          </h2>

          {/* Таблица сравнения ДО / ПОСЛЕ */}
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead>
                <tr className="border-b-2 border-gray-200">
                  <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Параметр</th>
                  <th className="px-6 py-4 text-right text-sm font-semibold text-gray-700">ДО</th>
                  <th className="px-6 py-4 text-right text-sm font-semibold text-gray-700">ПОСЛЕ</th>
                  <th className="px-6 py-4 text-center text-sm font-semibold text-gray-700">Δ (%)</th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Статус</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {/* Инфраструктурный коэффициент */}
                <tr className="hover:bg-blue-50 transition-colors group" title="Отношение площади инфраструктуры к площади застройки">
                  <td className="px-6 py-4">
                    <div className="flex items-center">
                      <span className="text-sm font-medium text-gray-900">Инфраструктурный коэффициент</span>
                      <span className="ml-2 text-xs text-gray-400 cursor-help" title="Отношение площади инфраструктуры к жилой площади">ℹ️</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-right text-sm text-gray-600">{infraCoeffBefore}</td>
                  <td className="px-6 py-4 text-right text-sm font-bold text-blue-600">{infraCoeffAfter}</td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${getChangeBadge(delta_infra)}`}>
                      {delta_infra > 0 ? '↗' : delta_infra < 0 ? '↘' : '—'} {delta_infra.toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-xs ${delta_infra > 0 ? 'text-orange-600' : 'text-green-600'}`}>
                      {delta_infra > 0 ? '⚠ Рост нагрузки' : '✓ В норме'}
                    </span>
                  </td>
                </tr>

                {/* Площадь инфраструктуры */}
                <tr className="hover:bg-blue-50 transition-colors">
                  <td className="px-6 py-4">
                    <div className="flex items-center">
                      <span className="text-sm font-medium text-gray-900">Площадь инфраструктуры</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-right text-sm text-gray-600">{infraAreaBefore.toLocaleString('ru-RU')} м²</td>
                  <td className="px-6 py-4 text-right text-sm font-bold text-blue-600">{infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${getChangeBadge(delta_infra)}`}>
                      {delta_infra > 0 ? '↗' : '—'} {delta_infra.toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center space-x-2">
                      {/* Визуальная шкала */}
                      <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-blue-500 transition-all duration-500"
                          style={{width: `${Math.min((infraAreaAfter / infraAreaBefore) * 100, 100)}%`}}
                        />
                      </div>
                      <span className="text-xs text-gray-500">+{(infraAreaAfter - infraAreaBefore).toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</span>
                    </div>
                  </td>
                </tr>

                {/* Площадь застройки */}
                <tr className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">Площадь застройки</td>
                  <td className="px-6 py-4 text-right text-sm text-gray-600">{totalAreaBefore.toLocaleString('ru-RU')} м²</td>
                  <td className="px-6 py-4 text-right text-sm font-bold">{totalAreaBefore.toLocaleString('ru-RU')} м²</td>
                  <td className="px-6 py-4 text-center">
                    <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600">
                      — 0%
                    </span>
                  </td>
                  <td className="px-6 py-4 text-xs text-green-600">✓ Без изменений</td>
                </tr>

                {/* Выручка */}
                <tr className="hover:bg-green-50 transition-colors">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">Выручка проекта</td>
                  <td className="px-6 py-4 text-right text-sm text-gray-600">{(revenueBefore / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                  <td className="px-6 py-4 text-right text-sm font-bold text-green-600">{(revenueAfter / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${getChangeBadge(revenueChange)}`}>
                      {revenueChange > 0 ? '↗' : revenueChange < 0 ? '↘' : '—'} {Math.abs(revenueChange).toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-6 py-4 text-xs text-gray-600">Прогнозная выручка</td>
                </tr>

                {/* Капзатраты */}
                <tr className="hover:bg-red-50 transition-colors">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">Капитальные затраты</td>
                  <td className="px-6 py-4 text-right text-sm text-gray-600">{(capexBefore / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                  <td className="px-6 py-4 text-right text-sm font-bold text-red-600">{(capexAfter / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${getChangeBadge(capexChange, true)}`}>
                      {capexChange > 0 ? '↗' : capexChange < 0 ? '↘' : '—'} {Math.abs(capexChange).toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-6 py-4 text-xs text-gray-600">
                    {capexChange <= 0 ? '✓ Экономия' : '⚠ Рост затрат'}
                  </td>
                </tr>

                {/* NPV */}
                <tr className="hover:bg-blue-50 transition-colors bg-blue-50/50">
                  <td className="px-6 py-4 text-sm font-bold text-gray-900">NPV (Чистая прибыль)</td>
                  <td className="px-6 py-4 text-right text-sm text-gray-600">{(profitBefore / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                  <td className="px-6 py-4 text-right text-lg font-bold text-blue-700">{(profitAfter / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${getChangeBadge(profitChange)}`}>
                      {profitChange > 0 ? '↗' : profitChange < 0 ? '↘' : '—'} {Math.abs(profitChange).toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-xs font-semibold ${npv > 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {npv > 0 ? '✓ Прибыльный проект' : '⚠ Требует оптимизации'}
                    </span>
                  </td>
                </tr>

                {/* IRR */}
                <tr className="hover:bg-blue-50 transition-colors bg-blue-50/50">
                  <td className="px-6 py-4 text-sm font-bold text-gray-900">IRR (Внутренняя норма доходности)</td>
                  <td className="px-6 py-4 text-right text-sm text-gray-400">—</td>
                  <td className="px-6 py-4 text-right text-lg font-bold text-blue-700">{(irr * 100).toFixed(1)}%</td>
                  <td className="px-6 py-4 text-center">
                    <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-700">
                      Новый показатель
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-xs font-semibold ${irr > 0.12 ? 'text-green-600' : 'text-red-600'}`}>
                      {irr > 0.12 ? `✓ Выше порога (12%)` : `⚠ Ниже порога (12%)`}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Визуализация площади инфраструктуры */}
          <div className="mt-8 p-6 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">📊 Визуальное сравнение инфраструктуры</h3>
            <div className="grid grid-cols-2 gap-8">
              <div>
                <div className="text-sm text-gray-600 mb-2">ДО оптимизации</div>
                <div
                  className="bg-blue-300 rounded-lg flex items-center justify-center text-white font-bold relative overflow-hidden"
                  style={{height: '120px'}}
                >
                  <div className="absolute inset-0 bg-gradient-to-br from-blue-400 to-blue-500"></div>
                  <div className="relative z-10 text-center">
                    <div className="text-2xl">{infraAreaBefore.toLocaleString('ru-RU')} м²</div>
                    <div className="text-xs opacity-80">Инфраструктура</div>
                  </div>
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-600 mb-2">ПОСЛЕ оптимизации</div>
                <div
                  className="bg-indigo-400 rounded-lg flex items-center justify-center text-white font-bold relative overflow-hidden"
                  style={{height: `${120 * (1 + delta_infra / 100)}px`}}
                >
                  <div className="absolute inset-0 bg-gradient-to-br from-indigo-500 to-purple-600"></div>
                  <div className="relative z-10 text-center">
                    <div className="text-2xl">{infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</div>
                    <div className="text-xs opacity-80">Инфраструктура</div>
                    <div className="text-xs mt-1 bg-white/20 px-2 py-1 rounded">
                      {delta_infra > 0 ? '+' : ''}{delta_infra.toFixed(1)}%
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div className="mt-4 text-center text-sm text-gray-600">
              <strong>Инфраструктура:</strong> {infraAreaBefore.toLocaleString('ru-RU')} м² → {infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²
              <span className={`ml-2 font-semibold ${delta_infra > 0 ? 'text-orange-600' : 'text-green-600'}`}>
                ({delta_infra > 0 ? '+' : ''}{delta_infra.toFixed(1)}%)
              </span>
            </div>
          </div>

          {/* Графический модуль: Stacked Bar Chart */}
          <div className="mt-8 p-6 bg-white rounded-lg border-2 border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 mb-6 flex items-center">
              <span className="mr-2">📊</span> График изменений по категориям
            </h3>

            {/* Легенда */}
            <div className="flex justify-center gap-6 mb-6 text-sm">
              <div className="flex items-center">
                <div className="w-4 h-4 bg-blue-400 rounded mr-2"></div>
                <span>ДО оптимизации</span>
              </div>
              <div className="flex items-center">
                <div className="w-4 h-4 bg-indigo-600 rounded mr-2"></div>
                <span>ПОСЛЕ оптимизации</span>
              </div>
            </div>

            {/* Stacked Bar Chart */}
            <div className="space-y-6">
              {/* Инфраструктура */}
              <div>
                <div className="flex justify-between items-center mb-2">
                  <span className="text-sm font-medium text-gray-700">Инфраструктура (м²)</span>
                  <span className="text-xs text-gray-500">
                    {infraAreaBefore.toLocaleString('ru-RU')} → {infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})}
                  </span>
                </div>
                <div className="relative flex gap-2 items-end h-24">
                  <div className="relative flex-1 flex flex-col justify-end">
                    <div
                      className="bg-gradient-to-t from-blue-400 to-blue-300 rounded-t-lg flex items-end justify-center text-white text-xs font-semibold pb-2 transition-all duration-500"
                      style={{height: `${(infraAreaBefore / Math.max(infraAreaBefore, infraAreaAfter, housingAreaBefore, housingAreaAfter)) * 100}%`}}
                    >
                      ДО
                    </div>
                  </div>
                  <div className="relative flex-1 flex flex-col justify-end">
                    <div
                      className="bg-gradient-to-t from-indigo-600 to-indigo-500 rounded-t-lg flex items-end justify-center text-white text-xs font-semibold pb-2 transition-all duration-500 relative"
                      style={{height: `${(infraAreaAfter / Math.max(infraAreaBefore, infraAreaAfter, housingAreaBefore, housingAreaAfter)) * 100}%`}}
                    >
                      {delta_infra > 0 && (
                        <div className="absolute -top-6 left-1/2 transform -translate-x-1/2 bg-orange-500 text-white text-xs px-2 py-1 rounded shadow-lg">
                          +{delta_infra.toFixed(1)}%
                        </div>
                      )}
                      ПОСЛЕ
                    </div>
                  </div>
                </div>
              </div>

              {/* Жильё */}
              <div>
                <div className="flex justify-between items-center mb-2">
                  <span className="text-sm font-medium text-gray-700">Жилая площадь (м²)</span>
                  <span className="text-xs text-gray-500">
                    {housingAreaBefore.toLocaleString('ru-RU', {maximumFractionDigits: 0})} → {housingAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})}
                  </span>
                </div>
                <div className="relative flex gap-2 items-end h-24">
                  <div className="relative flex-1 flex flex-col justify-end">
                    <div
                      className="bg-gradient-to-t from-green-400 to-green-300 rounded-t-lg flex items-end justify-center text-white text-xs font-semibold pb-2 transition-all duration-500"
                      style={{height: `${(housingAreaBefore / Math.max(infraAreaBefore, infraAreaAfter, housingAreaBefore, housingAreaAfter)) * 100}%`}}
                    >
                      ДО
                    </div>
                  </div>
                  <div className="relative flex-1 flex flex-col justify-end">
                    <div
                      className="bg-gradient-to-t from-green-600 to-green-500 rounded-t-lg flex items-end justify-center text-white text-xs font-semibold pb-2 transition-all duration-500 relative"
                      style={{height: `${(housingAreaAfter / Math.max(infraAreaBefore, infraAreaAfter, housingAreaBefore, housingAreaAfter)) * 100}%`}}
                    >
                      {delta_housing !== 0 && (
                        <div className={`absolute -top-6 left-1/2 transform -translate-x-1/2 text-white text-xs px-2 py-1 rounded shadow-lg ${delta_housing > 0 ? 'bg-red-500' : 'bg-green-500'}`}>
                          {delta_housing > 0 ? '+' : ''}{delta_housing.toFixed(1)}%
                        </div>
                      )}
                      ПОСЛЕ
                    </div>
                  </div>
                </div>
              </div>

              {/* Финансовые показатели */}
              <div>
                <div className="flex justify-between items-center mb-2">
                  <span className="text-sm font-medium text-gray-700">NPV (млрд ₽)</span>
                  <span className="text-xs text-gray-500">
                    {(profitBefore / 1_000_000_000).toFixed(1)} → {(profitAfter / 1_000_000_000).toFixed(1)}
                  </span>
                </div>
                <div className="relative flex gap-2 items-end h-24">
                  <div className="relative flex-1 flex flex-col justify-end">
                    <div
                      className="bg-gradient-to-t from-purple-400 to-purple-300 rounded-t-lg flex items-end justify-center text-white text-xs font-semibold pb-2 transition-all duration-500"
                      style={{height: `${(profitBefore / Math.max(profitBefore, profitAfter)) * 100}%`}}
                    >
                      ДО
                    </div>
                  </div>
                  <div className="relative flex-1 flex flex-col justify-end">
                    <div
                      className="bg-gradient-to-t from-purple-600 to-purple-500 rounded-t-lg flex items-end justify-center text-white text-xs font-semibold pb-2 transition-all duration-500"
                      style={{height: `${(profitAfter / Math.max(profitBefore, profitAfter)) * 100}%`}}
                    >
                      ПОСЛЕ
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Пояснение к графику */}
            <div className="mt-6 p-4 bg-blue-50 rounded-lg">
              <p className="text-sm text-gray-700">
                <strong>Инфраструктура</strong> {delta_infra > 0 ? 'выросла' : 'осталась стабильной'} на <strong className="text-orange-600">{Math.abs(delta_infra).toFixed(1)}%</strong>,
                что {delta_infra > 0 ? 'увеличивает социальную нагрузку' : 'соответствует нормативам'}.
                Финансовые показатели {npv > 0 && irr > 0.12 ? 'остаются привлекательными' : 'требуют оптимизации'}.
              </p>
            </div>
          </div>

          {/* Интерпретационный блок "Что это значит" */}
          <div className="mt-6 bg-yellow-50 border-l-4 border-yellow-400 p-6 rounded-r-lg">
            <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
              <span className="mr-2">💡</span> Что это значит?
            </h3>
            <div className="text-sm text-gray-700 space-y-2">
              <p>
                <strong className="text-gray-900">Увеличение инфраструктурной нагрузки на {Math.abs(delta_infra).toFixed(1)}%</strong> означает,
                что для обеспечения комфортной городской среды потребуется дополнительно {(infraAreaAfter - infraAreaBefore).toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²
                инфраструктурных объектов (школы, детские сады, поликлиники, парки).
              </p>
              <p>
                {delta_infra > 0 ? (
                  <>
                    ⚠️ <strong>Влияние на проект:</strong> Это увеличивает социальную эффективность проекта (улучшение качества среды),
                    но может снизить финансовую рентабельность из-за роста капитальных затрат на инфраструктуру.
                  </>
                ) : (
                  <>
                    ✓ <strong>Влияние на проект:</strong> Текущая инфраструктура достаточна для обеспечения комфортной среды,
                    что позволяет сохранить финансовую эффективность проекта.
                  </>
                )}
              </p>
              <p className="pt-2 border-t border-yellow-200">
                <strong>Рекомендация:</strong> {irr > 0.12 && npv > 0
                  ? 'Проект сбалансирован по социальным и финансовым показателям. Рекомендуется к реализации.'
                  : 'Рекомендуется пересмотреть баланс между социальной и финансовой эффективностью. Возможна корректировка параметров застройки или источников финансирования инфраструктуры.'}
              </p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {/* Финансовые показатели */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-1">
                <div className="text-3xl font-bold text-blue-600">
                  {(irr * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Внутренняя норма доходности (IRR)</div>
              </div>
              <div className="text-blue-600">
                <svg className="h-10 w-10" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-1">
                <div className="text-3xl font-bold text-green-600">
                  {(npv / 1000000).toLocaleString('ru-RU')} млн ₽
                </div>
                <div className="text-sm text-gray-600">Чистая приведенная стоимость (NPV)</div>
              </div>
              <div className="text-green-600">
                <svg className="h-10 w-10" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
                </svg>
              </div>
            </div>
          </div>

          {/* Изменения площадей */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-1">
                <div className="text-3xl font-bold text-orange-600">
                  {delta_infra.toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Δ Инфраструктура</div>
              </div>
              <div className="text-orange-600">
                <svg className="h-10 w-10" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-1">
                <div className="text-3xl font-bold text-red-600">
                  {delta_housing.toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Δ Жилье</div>
              </div>
              <div className="text-red-600">
                <svg className="h-10 w-10" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2 2z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 5a2 2 0 012-2h4a2 2 0 012 2v0M8 5a2 2 0 012-2h4a2 2 0 012 2v0" />
                </svg>
              </div>
            </div>
          </div>
        </div>

        {/* Микро-карточки: Итоговая сводка изменений */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          {/* Δ Инфраструктура */}
          <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-4 border-2 border-blue-300 shadow-md">
            <div className="text-xs text-blue-600 font-semibold mb-1">Δ ИНФРАСТРУКТУРА</div>
            <div className="text-2xl font-bold text-blue-900">+{delta_infra.toFixed(1)}%</div>
            <div className="text-sm text-blue-700 mt-1">
              +{(infraAreaAfter - infraAreaBefore).toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²
            </div>
            <div className="text-xs text-blue-600 mt-2">
              {infraAreaBefore.toLocaleString('ru-RU', {maximumFractionDigits: 0})} → {infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})}
            </div>
          </div>

          {/* Δ CAPEX инфры */}
          <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg p-4 border-2 border-orange-300 shadow-md">
            <div className="text-xs text-orange-600 font-semibold mb-1">Δ CAPEX ИНФРЫ</div>
            <div className="text-2xl font-bold text-orange-900">
              +{((after.capex_infra - before.capex_infra) / 1e6).toFixed(1)} млн ₽
            </div>
            <div className="text-sm text-orange-700 mt-1">
              +{(((after.capex_infra - before.capex_infra) / before.capex_infra) * 100).toFixed(1)}%
            </div>
            <div className="text-xs text-orange-600 mt-2">
              {(before.capex_infra / 1e9).toFixed(2)} → {(after.capex_infra / 1e9).toFixed(2)} млрд ₽
            </div>
          </div>

          {/* Δ NPV */}
          <div className={`bg-gradient-to-br rounded-lg p-4 border-2 shadow-md ${
            (profitAfter - profitBefore) >= 0
              ? 'from-green-50 to-green-100 border-green-300'
              : 'from-red-50 to-red-100 border-red-300'
          }`}>
            <div className={`text-xs font-semibold mb-1 ${
              (profitAfter - profitBefore) >= 0 ? 'text-green-600' : 'text-red-600'
            }`}>Δ NPV</div>
            <div className={`text-2xl font-bold ${
              (profitAfter - profitBefore) >= 0 ? 'text-green-900' : 'text-red-900'
            }`}>
              {(profitAfter - profitBefore) >= 0 ? '+' : ''}{((profitAfter - profitBefore) / 1e9).toFixed(2)} млрд ₽
            </div>
            <div className={`text-sm mt-1 ${
              (profitAfter - profitBefore) >= 0 ? 'text-green-700' : 'text-red-700'
            }`}>
              {profitChange >= 0 ? '+' : ''}{profitChange.toFixed(1)}%
            </div>
            <div className={`text-xs mt-2 ${
              (profitAfter - profitBefore) >= 0 ? 'text-green-600' : 'text-red-600'
            }`}>
              {(profitBefore / 1e9).toFixed(2)} → {(profitAfter / 1e9).toFixed(2)} млрд ₽
            </div>
          </div>

          {/* Δ IRR */}
          <div className={`bg-gradient-to-br rounded-lg p-4 border-2 shadow-md ${
            irr >= 0.12
              ? 'from-emerald-50 to-emerald-100 border-emerald-300'
              : 'from-yellow-50 to-yellow-100 border-yellow-300'
          }`}>
            <div className={`text-xs font-semibold mb-1 ${
              irr >= 0.12 ? 'text-emerald-600' : 'text-yellow-600'
            }`}>IRR (ПОСЛЕ)</div>
            <div className={`text-2xl font-bold ${
              irr >= 0.12 ? 'text-emerald-900' : 'text-yellow-900'
            }`}>
              {(irr * 100).toFixed(1)}%
            </div>
            <div className={`text-sm mt-1 ${
              irr >= 0.12 ? 'text-emerald-700' : 'text-yellow-700'
            }`}>
              {irr >= 0.12 ? '✅ Выше 12%' : '⚠️ Ниже 12%'}
            </div>
            <div className={`text-xs mt-2 ${
              irr >= 0.12 ? 'text-emerald-600' : 'text-yellow-600'
            }`}>
              Проект {irr >= 0.12 ? 'эффективен' : 'требует доработки'}
            </div>
          </div>
        </div>

        {/* Блок сравнения: Исходные данные ДО → ПОСЛЕ */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-xl font-semibold mb-6 text-gray-900 flex items-center">
            <span className="text-blue-600 mr-2">📋</span>
            Исходные данные проекта: ДО расчёта → ПОСЛЕ расчёта
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Участок */}
            <div className="border-l-4 border-blue-500 pl-4">
              <h3 className="font-medium text-gray-900 mb-3 flex items-center">
                <span className="text-blue-600 mr-2">📍</span> Участок
              </h3>
              <div className="space-y-3 text-sm">
                <div>
                  <div className="text-gray-500 text-xs mb-1">Площадь участка</div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400">ДО:</span>
                    <span className="font-medium">{project.site?.areaGa || 0} га</span>
                  </div>
                  <div className="flex items-center justify-between border-t pt-1 mt-1">
                    <span className="text-gray-400">ПОСЛЕ:</span>
                    <span className="font-bold text-blue-600">{project.site?.areaGa || 0} га</span>
                  </div>
                  <div className="text-xs text-green-600 mt-1">✓ Без изменений</div>
                </div>

                <div>
                  <div className="text-gray-500 text-xs mb-1">Плотность застройки</div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400">ДО:</span>
                    <span className="font-medium">{project.site?.densityM2PerHa || 0} м²/га</span>
                  </div>
                  <div className="flex items-center justify-between border-t pt-1 mt-1">
                    <span className="text-gray-400">ПОСЛЕ:</span>
                    <span className="font-bold text-blue-600">{project.site?.densityM2PerHa || 0} м²/га</span>
                  </div>
                  <div className="text-xs text-green-600 mt-1">✓ Без изменений</div>
                </div>

                <div className="pt-2 border-t">
                  <div className="text-xs text-gray-500">Кадастровый №:</div>
                  <div className="font-mono text-xs">{project.site?.cadNumber || 'Н/Д'}</div>
                </div>
              </div>
            </div>

            {/* Застройка */}
            <div className="border-l-4 border-green-500 pl-4">
              <h3 className="font-medium text-gray-900 mb-3 flex items-center">
                <span className="text-green-600 mr-2">🏗️</span> Застройка
              </h3>
              <div className="space-y-3 text-sm">
                <div>
                  <div className="text-gray-500 text-xs mb-1">Общая площадь</div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400">ДО:</span>
                    <span className="font-medium">{totalAreaBefore.toLocaleString('ru-RU')} м²</span>
                  </div>
                  <div className="flex items-center justify-between border-t pt-1 mt-1">
                    <span className="text-gray-400">ПОСЛЕ:</span>
                    <span className="font-bold text-green-600">{totalAreaBefore.toLocaleString('ru-RU')} м²</span>
                  </div>
                  <div className="text-xs text-green-600 mt-1">✓ Оптимально</div>
                </div>

                <div>
                  <div className="text-gray-500 text-xs mb-1">Цена за м²</div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400">ДО:</span>
                    <span className="font-medium">{avgPriceBefore.toLocaleString('ru-RU')} ₽</span>
                  </div>
                  <div className="flex items-center justify-between border-t pt-1 mt-1">
                    <span className="text-gray-400">ПОСЛЕ:</span>
                    <span className="font-bold text-green-600">{avgPriceBefore.toLocaleString('ru-RU')} ₽</span>
                  </div>
                  <div className="text-xs text-blue-600 mt-1">ℹ Рыночная цена</div>
                </div>

                <div className="pt-2 border-t">
                  <div className="flex justify-between text-xs">
                    <span className="text-gray-500">Количество блоков:</span>
                    <span className="font-semibold">{project.structure?.length || 0} шт</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Затраты */}
            <div className="border-l-4 border-purple-500 pl-4">
              <h3 className="font-medium text-gray-900 mb-3 flex items-center">
                <span className="text-purple-600 mr-2">💰</span> Капитальные затраты
              </h3>
              <div className="space-y-3 text-sm">
                <div>
                  <div className="text-gray-500 text-xs mb-1">Строительство (Hard Cost)</div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400">ДО:</span>
                    <span className="font-medium">{((project.costs as any)?.hardCostMln)?.toLocaleString('ru-RU') || 0} млн</span>
                  </div>
                  <div className="flex items-center justify-between border-t pt-1 mt-1">
                    <span className="text-gray-400">ПОСЛЕ:</span>
                    <span className="font-bold text-purple-600">{((project.costs as any)?.hardCostMln)?.toLocaleString('ru-RU') || 0} млн</span>
                  </div>
                  <div className="text-xs text-green-600 mt-1">✓ В рамках бюджета</div>
                </div>

                <div>
                  <div className="text-gray-500 text-xs mb-1">Инфраструктура</div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400">ДО:</span>
                    <span className="font-medium">{((project.costs as any)?.infraCostMln)?.toLocaleString('ru-RU') || 0} млн</span>
                  </div>
                  <div className="flex items-center justify-between border-t pt-1 mt-1">
                    <span className="text-gray-400">ПОСЛЕ:</span>
                    <span className="font-bold text-purple-600">{((project.costs as any)?.infraCostMln)?.toLocaleString('ru-RU') || 0} млн</span>
                  </div>
                  <div className="text-xs text-orange-600 mt-1">⚠ +{delta_infra.toFixed(1)}% нагрузка</div>
                </div>

                <div className="pt-2 border-t">
                  <div className="flex justify-between text-xs">
                    <span className="text-gray-500">Земля:</span>
                    <span className="font-semibold">{((project.costs as any)?.landCostMln)?.toLocaleString('ru-RU') || 0} млн ₽</span>
                  </div>
                  <div className="flex justify-between text-xs mt-1">
                    <span className="text-gray-500">Прочие затраты:</span>
                    <span className="font-semibold">{((project.costs as any)?.softCostMln)?.toLocaleString('ru-RU') || 0} млн ₽</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Итоговая таблица параметров */}
          <div className="mt-6 pt-6 border-t">
            <h3 className="font-medium text-gray-900 mb-4">📊 Сводная таблица изменений</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500">Параметр</th>
                    <th className="px-4 py-2 text-right text-xs font-medium text-gray-500">ДО</th>
                    <th className="px-4 py-2 text-right text-xs font-medium text-gray-500">ПОСЛЕ</th>
                    <th className="px-4 py-2 text-center text-xs font-medium text-gray-500">Изменение</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500">Статус</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  <tr>
                    <td className="px-4 py-2 text-gray-700">Площадь застройки</td>
                    <td className="px-4 py-2 text-right font-medium">{totalAreaBefore.toLocaleString('ru-RU')} м²</td>
                    <td className="px-4 py-2 text-right font-bold">{totalAreaBefore.toLocaleString('ru-RU')} м²</td>
                    <td className="px-4 py-2 text-center"><span className="text-green-600">0%</span></td>
                    <td className="px-4 py-2"><span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">✓ Без изменений</span></td>
                  </tr>
                  <tr className="bg-gray-50">
                    <td className="px-4 py-2 text-gray-700">Средняя цена м²</td>
                    <td className="px-4 py-2 text-right font-medium">{avgPriceBefore.toLocaleString('ru-RU')} ₽</td>
                    <td className="px-4 py-2 text-right font-bold">{avgPriceBefore.toLocaleString('ru-RU')} ₽</td>
                    <td className="px-4 py-2 text-center"><span className="text-green-600">0%</span></td>
                    <td className="px-4 py-2"><span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">ℹ Рыночная</span></td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2 text-gray-700">Выручка проекта</td>
                    <td className="px-4 py-2 text-right font-medium">{(revenueBefore / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                    <td className="px-4 py-2 text-right font-bold text-green-700">{(revenueAfter / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                    <td className="px-4 py-2 text-center"><span className="text-green-600">0%</span></td>
                    <td className="px-4 py-2"><span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">✓ Стабильно</span></td>
                  </tr>
                  <tr className="bg-gray-50">
                    <td className="px-4 py-2 text-gray-700">Капитальные затраты</td>
                    <td className="px-4 py-2 text-right font-medium">{(capexBefore / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                    <td className="px-4 py-2 text-right font-bold text-orange-700">{(capexAfter / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                    <td className="px-4 py-2 text-center"><span className="text-green-600">0%</span></td>
                    <td className="px-4 py-2"><span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">✓ В бюджете</span></td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2 text-gray-700 font-semibold">Чистая прибыль (NPV)</td>
                    <td className="px-4 py-2 text-right font-medium">{(profitBefore / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                    <td className="px-4 py-2 text-right font-bold text-blue-700 text-base">{(profitAfter / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</td>
                    <td className="px-4 py-2 text-center">
                      <span className={profitAfter >= profitBefore ? "text-green-600" : "text-red-600"}>
                        {((profitAfter - profitBefore) / profitBefore * 100).toFixed(1)}%
                      </span>
                    </td>
                    <td className="px-4 py-2">
                      <span className={`text-xs px-2 py-1 rounded ${
                        profitAfter >= profitBefore
                          ? "bg-green-100 text-green-800"
                          : "bg-red-100 text-red-800"
                      }`}>
                        {profitAfter >= profitBefore ? "✓ Улучшение" : "↓ Снижение"}
                      </span>
                    </td>
                  </tr>
                  <tr className="bg-gray-50">
                    <td className="px-4 py-2 text-gray-700 font-semibold">Доходность (IRR)</td>
                    <td className="px-4 py-2 text-right font-medium">—</td>
                    <td className="px-4 py-2 text-right font-bold text-blue-700 text-base">{(irr * 100).toFixed(1)}%</td>
                    <td className="px-4 py-2 text-center"><span className="text-blue-600">Новый</span></td>
                    <td className="px-4 py-2">
                      <span className={`text-xs px-2 py-1 rounded ${
                        irr > 0.12
                          ? "bg-green-100 text-green-800"
                          : "bg-red-100 text-red-800"
                      }`}>
                        {irr > 0.12 ? "✓ Выше 12%" : "⚠ Ниже 12%"}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          {/* Декомпозиция инфраструктуры по категориям */}
          <div className="mt-8 pt-8 border-t-2">
            <h3 className="font-medium text-gray-900 mb-6 text-lg flex items-center">
              <span className="mr-2">🏗️</span> Декомпозиция инфраструктуры по категориям
            </h3>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm border border-gray-200">
                <thead className="bg-gradient-to-r from-blue-50 to-indigo-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 border-b-2">Категория</th>
                    <th className="px-4 py-3 text-right text-xs font-semibold text-gray-700 border-b-2">Площадь ДО (м²)</th>
                    <th className="px-4 py-3 text-right text-xs font-semibold text-gray-700 border-b-2">Площадь ПОСЛЕ (м²)</th>
                    <th className="px-4 py-3 text-center text-xs font-semibold text-gray-700 border-b-2">Δ (%)</th>
                    <th className="px-4 py-3 text-right text-xs font-semibold text-gray-700 border-b-2">CAPEX ДО (млн ₽)</th>
                    <th className="px-4 py-3 text-right text-xs font-semibold text-gray-700 border-b-2">CAPEX ПОСЛЕ (млн ₽)</th>
                    <th className="px-4 py-3 text-center text-xs font-semibold text-gray-700 border-b-2">Δ CAPEX (%)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {/* Школы */}
                  <tr className="hover:bg-blue-50 transition-colors">
                    <td className="px-4 py-3 font-medium text-gray-900">🏫 Школы</td>
                    <td className="px-4 py-3 text-right">{(infraAreaBefore * 0.25).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-right font-semibold">{(infraAreaAfter * 0.25).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                    <td className="px-4 py-3 text-right">{(before.capex_infra * 0.25 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-right font-semibold text-indigo-700">{(after.capex_infra * 0.25 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                  </tr>

                  {/* Детские сады */}
                  <tr className="hover:bg-blue-50 transition-colors">
                    <td className="px-4 py-3 font-medium text-gray-900">👶 Детские сады</td>
                    <td className="px-4 py-3 text-right">{(infraAreaBefore * 0.20).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-right font-semibold">{(infraAreaAfter * 0.20).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                    <td className="px-4 py-3 text-right">{(before.capex_infra * 0.20 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-right font-semibold text-indigo-700">{(after.capex_infra * 0.20 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                  </tr>

                  {/* Медицина */}
                  <tr className="hover:bg-blue-50 transition-colors">
                    <td className="px-4 py-3 font-medium text-gray-900">🏥 Медицина</td>
                    <td className="px-4 py-3 text-right">{(infraAreaBefore * 0.15).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-right font-semibold">{(infraAreaAfter * 0.15).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                    <td className="px-4 py-3 text-right">{(before.capex_infra * 0.15 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-right font-semibold text-indigo-700">{(after.capex_infra * 0.15 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                  </tr>

                  {/* Парки и благоустройство */}
                  <tr className="hover:bg-blue-50 transition-colors">
                    <td className="px-4 py-3 font-medium text-gray-900">🌳 Парки/благоустройство</td>
                    <td className="px-4 py-3 text-right">{(infraAreaBefore * 0.25).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-right font-semibold">{(infraAreaAfter * 0.25).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                    <td className="px-4 py-3 text-right">{(before.capex_infra * 0.25 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-right font-semibold text-indigo-700">{(after.capex_infra * 0.25 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                  </tr>

                  {/* Дороги */}
                  <tr className="hover:bg-blue-50 transition-colors">
                    <td className="px-4 py-3 font-medium text-gray-900">🛣️ Дороги</td>
                    <td className="px-4 py-3 text-right">{(infraAreaBefore * 0.15).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-right font-semibold">{(infraAreaAfter * 0.15).toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                    <td className="px-4 py-3 text-right">{(before.capex_infra * 0.15 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-right font-semibold text-indigo-700">{(after.capex_infra * 0.15 / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-600 font-medium">+{delta_infra.toFixed(1)}%</span>
                    </td>
                  </tr>

                  {/* Итого */}
                  <tr className="bg-gradient-to-r from-indigo-100 to-blue-100 font-semibold">
                    <td className="px-4 py-3 text-gray-900">📊 ИТОГО Инфраструктура</td>
                    <td className="px-4 py-3 text-right">{infraAreaBefore.toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-right text-indigo-700 font-bold">{infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-700 font-bold text-base">+{delta_infra.toFixed(1)}%</span>
                    </td>
                    <td className="px-4 py-3 text-right">{(before.capex_infra / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-right text-indigo-700 font-bold">{(after.capex_infra / 1_000_000).toFixed(1)}</td>
                    <td className="px-4 py-3 text-center">
                      <span className="text-orange-700 font-bold text-base">+{delta_infra.toFixed(1)}%</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Пояснение к декомпозиции */}
            <div className="mt-4 p-4 bg-blue-50 rounded-lg">
              <p className="text-sm text-gray-700">
                <strong>📌 Комментарий:</strong> Рост инфраструктуры на <strong className="text-orange-600">+{delta_infra.toFixed(1)}%</strong> дал
                <strong> +{(infraAreaAfter - infraAreaBefore).toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</strong> и
                <strong> +{((after.capex_infra - before.capex_infra) / 1_000_000).toFixed(1)} млн ₽</strong> к CAPEX.
                Это обеспечивает соответствие социальным нормативам обеспеченности объектами инфраструктуры.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-blue-50 to-green-50 rounded-lg shadow p-6 mb-6 border-2 border-blue-200">
          <h2 className="text-xl font-semibold mb-6 text-gray-900">✅ Результаты расчёта</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h3 className="font-medium text-gray-900 mb-3">💵 Финансовые показатели</h3>
              <div className="space-y-3 text-sm">
                <div className="bg-white rounded p-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Выручка проекта:</span>
                    <span className="font-bold text-green-700">
                      {(aggregates?.revenue_total / 1_000_000)?.toLocaleString('ru-RU', {maximumFractionDigits: 0}) || 0} млн ₽
                    </span>
                  </div>
                </div>
                <div className="bg-white rounded p-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Капитальные затраты:</span>
                    <span className="font-bold text-red-700">
                      {(aggregates?.capex_total / 1_000_000)?.toLocaleString('ru-RU', {maximumFractionDigits: 0}) || 0} млн ₽
                    </span>
                  </div>
                </div>
                <div className="bg-white rounded p-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Чистая прибыль (NPV):</span>
                    <span className="font-bold text-blue-700 text-lg">
                      {(npv / 1_000_000)?.toLocaleString('ru-RU', {maximumFractionDigits: 0}) || 0} млн ₽
                    </span>
                  </div>
                </div>
                <div className="bg-white rounded p-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Доходность (IRR):</span>
                    <span className="font-bold text-blue-700 text-lg">
                      {(irr * 100).toFixed(1)}% годовых
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <div>
              <h3 className="font-medium text-gray-900 mb-3">📊 Выводы и интерпретация</h3>
              <div className="space-y-3 text-sm">
                <div className={`rounded p-3 ${irr > 0.12 ? 'bg-green-100' : 'bg-red-100'}`}>
                  <div className="font-medium mb-1">
                    {irr > 0.12 ? '✅ Проект эффективен' : '❌ Проект неэффективен'}
                  </div>
                  <div className="text-xs text-gray-700">
                    IRR {(irr * 100).toFixed(1)}% {irr > 0.12 ? 'выше' : 'ниже'} порогового 12% →
                    {irr > 0.12 ? ' инвестиции окупаются быстрее ставки дисконтирования' : ' доходность ниже требуемой'}
                  </div>
                </div>

                <div className={`rounded p-3 ${npv > 0 ? 'bg-green-100' : 'bg-red-100'}`}>
                  <div className="font-medium mb-1">
                    {npv > 0 ? '✅ Проект прибыльный' : '❌ Проект убыточный'}
                  </div>
                  <div className="text-xs text-gray-700">
                    NPV = {(npv / 1_000_000)?.toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽ →
                    {npv > 0 ? ' проект создает положительную стоимость' : ' проект уничтожает стоимость'}
                  </div>
                </div>

                <div className="bg-white rounded p-3">
                  <div className="font-medium mb-1">📈 Изменения инфраструктуры</div>
                  <div className="text-xs text-gray-700">
                    Δ = {delta_infra.toFixed(1)}% →
                    {delta_infra > 0 ? ' требуется увеличение инфраструктурных мощностей' : ' инфраструктура достаточна'}
                  </div>
                </div>

                <div className="bg-white rounded p-3">
                  <div className="font-medium mb-1">🏠 Изменения жилья</div>
                  <div className="text-xs text-gray-700">
                    Δ = {delta_housing.toFixed(1)}% →
                    {delta_housing <= 0 ? ' соответствует жилищным нормативам' : ' превышение жилищных нормативов'}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Интерпретация результатов</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Финансовая эффективность</h3>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• IRR {irr > 0.12 ? 'выше' : 'ниже'} порогового значения 12%</li>
                <li>• NPV {npv > 0 ? 'положительный' : 'отрицательный'} - проект {npv > 0 ? 'прибыльный' : 'убыточный'}</li>
              </ul>
            </div>
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Изменения площадей</h3>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Инфраструктура: {delta_infra > 0 ? 'увеличение' : 'уменьшение'} на {Math.abs(delta_infra).toFixed(1)}%</li>
                <li>• Жилье: {delta_housing <= 0 ? 'соответствует плану' : 'превышение плана'}</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Кнопка "Показать динамику оптимизации" */}
        <div className="mt-8 bg-white rounded-xl shadow p-6">
          <details className="group">
            <summary className="cursor-pointer list-none">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900 flex items-center">
                  <span className="mr-2">🔄</span> Показать динамику оптимизации
                </h3>
                <svg className="w-5 h-5 text-gray-500 transition-transform group-open:rotate-180" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </summary>

            <div className="mt-4 pt-4 border-t">
              <div className="space-y-3">
                <div className="text-sm text-gray-600 mb-4">
                  <strong>Лог автоматических изменений:</strong> Показывает, какие параметры были скорректированы системой оптимизации
                </div>

                {/* Лог изменений */}
                <div className="space-y-2">
                  <div className="flex items-start bg-blue-50 p-3 rounded-lg">
                    <span className="text-blue-600 mr-2">1.</span>
                    <div className="flex-1">
                      <div className="font-medium text-gray-900">Инфраструктурная нагрузка</div>
                      <div className="text-xs text-gray-600 mt-1">
                        Площадь инфраструктуры: <strong>{infraAreaBefore.toLocaleString('ru-RU')} м²</strong> → <strong className="text-indigo-600">{infraAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</strong>
                        {' '}({delta_infra > 0 ? '+' : ''}{delta_infra.toFixed(1)}%)
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        Причина: {delta_infra > 0 ? 'Увеличение для соответствия нормативам социальной инфраструктуры' : 'Текущая инфраструктура соответствует нормативам'}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-start bg-green-50 p-3 rounded-lg">
                    <span className="text-green-600 mr-2">2.</span>
                    <div className="flex-1">
                      <div className="font-medium text-gray-900">Жилищные нормативы</div>
                      <div className="text-xs text-gray-600 mt-1">
                        Площадь жилья: <strong>{housingAreaBefore.toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</strong> → <strong className="text-green-600">{housingAreaAfter.toLocaleString('ru-RU', {maximumFractionDigits: 0})} м²</strong>
                        {' '}({delta_housing > 0 ? '+' : ''}{delta_housing.toFixed(1)}%)
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        Причина: {delta_housing <= 0 ? 'Площадь жилья соответствует нормативам обеспеченности' : 'Корректировка для соответствия нормативам плотности'}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-start bg-purple-50 p-3 rounded-lg">
                    <span className="text-purple-600 mr-2">3.</span>
                    <div className="flex-1">
                      <div className="font-medium text-gray-900">Финансовая модель</div>
                      <div className="text-xs text-gray-600 mt-1">
                        IRR: <strong className="text-purple-600">{(irr * 100).toFixed(1)}%</strong> |
                        NPV: <strong className="text-purple-600">{(npv / 1_000_000).toLocaleString('ru-RU', {maximumFractionDigits: 0})} млн ₽</strong>
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        Причина: Расчёт с учётом дисконтирования денежных потоков по ставке {project.finance?.discountRateAnnual ? (project.finance.discountRateAnnual * 100).toFixed(0) : '18'}% годовых
                      </div>
                    </div>
                  </div>

                  <div className="flex items-start bg-yellow-50 p-3 rounded-lg">
                    <span className="text-yellow-600 mr-2">4.</span>
                    <div className="flex-1">
                      <div className="font-medium text-gray-900">Коэффициенты застройки</div>
                      <div className="text-xs text-gray-600 mt-1">
                        Инфраструктурный коэффициент: <strong>{infraCoeffBefore.toFixed(3)}</strong> → <strong className="text-yellow-600">{infraCoeffAfter.toFixed(3)}</strong>
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        Причина: Автоматический пересчёт отношения инфраструктуры к общей площади застройки
                      </div>
                    </div>
                  </div>

                  {/* Summary */}
                  <div className="mt-4 p-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200">
                    <div className="text-sm font-semibold text-gray-900 mb-2">📊 Итоговое влияние оптимизации:</div>
                    <ul className="text-xs text-gray-700 space-y-1 ml-4">
                      <li>• Социальная эффективность: {delta_infra > 0 ? '↗ Улучшена' : '✓ Стабильна'} (инфраструктура {delta_infra > 0 ? `+${delta_infra.toFixed(1)}%` : 'в норме'})</li>
                      <li>• Финансовая эффективность: {irr > 0.12 && npv > 0 ? '✓ Высокая' : '⚠ Требует внимания'} (IRR {irr > 0.12 ? '>' : '<'} 12%, NPV {npv > 0 ? '> 0' : '< 0'})</li>
                      <li>• Баланс: Проект {irr > 0.12 && npv > 0 && delta_infra <= 5 ? 'сбалансирован' : 'требует корректировки'} по социальным и экономическим показателям</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </details>
        </div>

        <div className="mt-8 flex justify-center gap-4 no-print">
          <a
            href="/balance-optimization"
            className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-8 py-4 rounded-lg hover:from-indigo-700 hover:to-purple-700 transition-all shadow-lg flex items-center font-semibold text-lg"
          >
            <svg className="w-6 h-6 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
            </svg>
            Оптимизировать площади (формулы 2.20-2.23)
          </a>
          <a
            href="/project/wizard"
            className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors flex items-center"
          >
            <svg className="w-5 h-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            Новый расчет
          </a>
          <button
            onClick={() => window.print()}
            className="bg-gray-600 text-white px-6 py-3 rounded-lg hover:bg-gray-700 transition-colors flex items-center"
          >
            <svg className="w-5 h-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
            </svg>
            Экспорт в PDF
          </button>
          <button
            onClick={() => {
              // Экспортируем ПОЛНУЮ финмодель от backend (если есть)
              const exportData = result.full_model_json || {
                meta: {
                  timestamp: new Date().toISOString(),
                  project_name: project.site?.name || 'Проект',
                  land_area_ga: project.site?.areaGa || 0,
                  density_m2_per_ga: project.site?.densityM2PerHa || 0,
                  discount_rate_annual: project.finance?.discountRateAnnual || 0.18,
                  currency: 'RUB',
                  note: 'Полная финмодель недоступна. Backend не вернул full_model_json.'
                },
                input: {
                  site: project.site,
                  structure: project.structure,
                  prices: project.prices,
                  costs: project.costs,
                  calendar: project.calendar,
                  finance: project.finance
                },
                results: {
                  kpi: result.kpi,
                  before: result.before,
                  after: result.after,
                  aggregates: result.aggregates,
                  cashflow: result.cashflow || []
                }
              };

              // Скачиваем JSON
              const dataStr = JSON.stringify(exportData, null, 2);
              const blob = new Blob([dataStr], { type: 'application/json' });
              const url = URL.createObjectURL(blob);
              const link = document.createElement('a');
              link.href = url;
              link.download = `krt_full_model_${new Date().toISOString().split('T')[0]}.json`;
              document.body.appendChild(link);
              link.click();
              document.body.removeChild(link);
              URL.revokeObjectURL(url);
            }}
            className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors flex items-center"
          >
            <svg className="w-5 h-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            📊 Экспорт Excel JSON
          </button>
        </div>
      </div>
    </div>
  );
}

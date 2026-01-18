import { useProjectStore } from '../../../app/store/projectStore';
import { CalendarConfig } from '../../../services/contracts';

export default function StepCalendar() {
  const { project, setCalendar } = useProjectStore();

  const calendar = project?.calendar || {
    preDevQuarters: 4,
    designQuarters: 4,
    constructionQuarters: 12,
    landscapingQuarters: 4,
    salesStartPhase: "после_РС",
    salesPaceDuringConstructionPct: 25,
    salesPaceAfterCommissionPct: 75,
  };

  const updateCalendar = (field: keyof CalendarConfig, value: any) => {
    const updated = { ...calendar, [field]: value };
    setCalendar(updated);
  };

  const totalQuarters = calendar.preDevQuarters + calendar.designQuarters +
                       calendar.constructionQuarters + calendar.landscapingQuarters;
  const totalYears = Math.ceil(totalQuarters / 4);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Календарный план</h2>
        <p className="text-gray-600">
          Определите сроки реализации проекта по этапам
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Этапы реализации</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Подготовка участка, кварталов
            </label>
            <input
              type="number"
              min="1"
              value={calendar.preDevQuarters}
              onChange={(e) => updateCalendar('preDevQuarters', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Проектирование, кварталов
            </label>
            <input
              type="number"
              min="1"
              value={calendar.designQuarters}
              onChange={(e) => updateCalendar('designQuarters', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Строительство, кварталов
            </label>
            <input
              type="number"
              min="1"
              value={calendar.constructionQuarters}
              onChange={(e) => updateCalendar('constructionQuarters', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Благоустройство, кварталов
            </label>
            <input
              type="number"
              min="1"
              value={calendar.landscapingQuarters}
              onChange={(e) => updateCalendar('landscapingQuarters', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-lg font-medium text-gray-900">Продажи</h3>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Фаза начала продаж
            </label>
            <div className="space-y-2">
              <label className="flex items-center">
                <input
                  type="radio"
                  name="salesStartPhase"
                  value="до_РС"
                  checked={calendar.salesStartPhase === "до_РС"}
                  onChange={(e) => updateCalendar('salesStartPhase', e.target.value)}
                  className="focus:ring-blue-500 h-4 w-4 text-blue-600 border-gray-300"
                />
                <span className="ml-2 text-sm">До разрешения на строительство</span>
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  name="salesStartPhase"
                  value="после_РС"
                  checked={calendar.salesStartPhase === "после_РС"}
                  onChange={(e) => updateCalendar('salesStartPhase', e.target.value)}
                  className="focus:ring-blue-500 h-4 w-4 text-blue-600 border-gray-300"
                />
                <span className="ml-2 text-sm">После разрешения на строительство</span>
              </label>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Темп продаж во время стр-ва, %/кв
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={calendar.salesPaceDuringConstructionPct || 0}
              onChange={(e) => updateCalendar('salesPaceDuringConstructionPct', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Темп продаж после ввода, %/кв
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={calendar.salesPaceAfterCommissionPct || 0}
              onChange={(e) => updateCalendar('salesPaceAfterCommissionPct', Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>
      </div>

      {/* Визуализация календаря */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h3 className="font-medium mb-3">Общая продолжительность: {totalQuarters} кварталов (~{totalYears} лет)</h3>

        <div className="flex space-x-1 mb-2">
          {Array.from({ length: totalQuarters }, (_, i) => {
            let phase = '';
            let color = 'bg-gray-300';

            const quarter = i + 1;
            if (quarter <= calendar.preDevQuarters) {
              phase = 'Подготовка';
              color = 'bg-yellow-400';
            } else if (quarter <= calendar.preDevQuarters + calendar.designQuarters) {
              phase = 'Проект';
              color = 'bg-blue-400';
            } else if (quarter <= calendar.preDevQuarters + calendar.designQuarters + calendar.constructionQuarters) {
              phase = 'Стр-во';
              color = 'bg-red-400';
            } else {
              phase = 'Благоустр.';
              color = 'bg-green-400';
            }

            return (
              <div key={i} className="flex-1">
                <div className={`h-8 ${color} rounded-sm`} title={`Квартал ${quarter}: ${phase}`} />
              </div>
            );
          })}
        </div>

        <div className="flex justify-between text-xs text-gray-600">
          <span>Подготовка ({calendar.preDevQuarters} кв)</span>
          <span>Проектирование ({calendar.designQuarters} кв)</span>
          <span>Строительство ({calendar.constructionQuarters} кв)</span>
          <span>Благоустройство ({calendar.landscapingQuarters} кв)</span>
        </div>
      </div>
    </div>
  );
}

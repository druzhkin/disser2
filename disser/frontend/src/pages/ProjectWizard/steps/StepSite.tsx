import { useProjectStore } from '../../../app/store/projectStore';
import SiteForm from '../../../components/forms/SiteForm';

export default function StepSite() {
  const { project } = useProjectStore();

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Паспорт участка</h2>
        <p className="text-gray-600">
          Укажите основные характеристики земельного участка для развития
        </p>
      </div>

      <div className="bg-gray-50 p-4 rounded-lg">
        <SiteForm />
      </div>

      {project?.site && (
        <div className="bg-blue-50 p-4 rounded-lg">
          <h3 className="font-medium text-blue-900 mb-2">Текущие данные участка</h3>
          <dl className="text-sm text-blue-800">
            <div>Название: {project.site.name || "—"}</div>
            <div>Кадастровый номер: {project.site.cadNumber || "—"}</div>
            <div>Площадь: {project.site.areaGa ? `${project.site.areaGa} га` : "—"}</div>
            <div>Плотность: {project.site.densityM2PerHa ? `${project.site.densityM2PerHa} м²/га` : "—"}</div>
          </dl>
        </div>
      )}

      <div className="bg-blue-50 p-4 rounded-lg">
        <h3 className="font-medium text-blue-900 mb-2">Информация</h3>
        <ul className="text-sm text-blue-800 space-y-1">
          <li>• Название участка будет использоваться в отчетах</li>
          <li>• Кадастровый номер должен быть в формате 77:04:0003006:5823</li>
          <li>• Площадь участка влияет на расчетные показатели</li>
          <li>• Плотность застройки определяет максимально возможную площадь зданий</li>
        </ul>
      </div>
    </div>
  );
}

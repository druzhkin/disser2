import { useNavigate } from "react-router-dom";
import { useProjectStore } from "../../../app/store/projectStore";

export default function StepReview() {
  const navigate = useNavigate();
  const { project, calcFinance } = useProjectStore();

  const handleCalculate = async () => {
    try {
      console.log("Loading project:", project);
      await calcFinance(navigate);
      console.log("Calculation result: ✅");
    } catch (e) {
      console.error("Calculation failed:", e);
      alert("Ошибка расчёта. Проверьте API и логи.");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Обзор проекта</h2>
        <p className="text-gray-600">
          Проверьте все введенные параметры перед запуском расчета
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Участок */}
        <section className="bg-white p-4 rounded-lg shadow">
          <h4 className="font-semibold mb-2">Участок</h4>
          <div>Название: {project.site.name || "—"}</div>
          <div>Адрес: {project.site.address || "—"}</div>
          <div>Кадастровый номер: {project.site.cadNumber || "—"}</div>
          <div>Площадь: {project.site.areaGa?.toLocaleString("ru-RU") ?? "—"} га</div>
          <div>Плотность: {project.site.densityM2PerHa?.toLocaleString("ru-RU") ?? "—"} м²/га</div>
        </section>

        {/* Структура */}
        <section className="bg-white p-4 rounded-lg shadow">
          <h4 className="font-semibold mb-2">Структура</h4>
          {project.structure.length === 0 ? (
            <div>Не задана</div>
          ) : (
            project.structure.map((block, idx) => (
              <div key={idx}>
                {block.code}: {block.areaM2 ? block.areaM2.toLocaleString("ru-RU") + " м²" : block.qtyUnits ? block.qtyUnits + " ед." : "—"}
              </div>
            ))
          )}
        </section>

        {/* Цены */}
        <section className="bg-white p-4 rounded-lg shadow">
          <h4 className="font-semibold mb-2">Цены</h4>
          <div>Жилье: {project.prices.resiPrice?.toLocaleString("ru-RU") ?? "—"} ₽/м²</div>
          <div>Апартаменты: {project.prices.aptsPrice?.toLocaleString("ru-RU") ?? "—"} ₽/м²</div>
          <div>Коммерция: {project.prices.commPriceShell?.toLocaleString("ru-RU") ?? "—"} ₽/м²</div>
          <div>Парковка: {project.prices.parkingPricePerUnit?.toLocaleString("ru-RU") ?? "—"} ₽/место</div>
        </section>

        {/* Календарь */}
        <section className="bg-white p-4 rounded-lg shadow">
          <h4 className="font-semibold mb-2">Календарь</h4>
          <div>Подготовка: {project.calendar.preDevQuarters ?? "—"} кв.</div>
          <div>Проектирование: {project.calendar.designQuarters ?? "—"} кв.</div>
          <div>Строительство: {project.calendar.constructionQuarters ?? "—"} кв.</div>
          <div>Благоустройство: {project.calendar.landscapingQuarters ?? "—"} кв.</div>
        </section>

        {/* Финансы */}
        <section className="bg-white p-4 rounded-lg shadow">
          <h4 className="font-semibold mb-2">Финансы</h4>
          <div>НДС: {(project.finance.vatPct)?.toFixed(1) ?? "—"}%</div>
          <div>Налог на имущество: {(project.finance.propertyTaxPct)?.toFixed(1) ?? "—"}%</div>
          <div>Налог на прибыль: {(project.finance.incomeTaxPct)?.toFixed(1) ?? "—"}%</div>
        </section>
      </div>

      <div className="flex justify-center">
        <button className="btn btn-primary" onClick={handleCalculate}>
          Рассчитать проект
        </button>
      </div>
    </div>
  );
}
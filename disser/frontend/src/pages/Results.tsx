import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { FileText, FileSpreadsheet, Zap, Loader2, Building2 } from 'lucide-react';
import { formatCurrency, formatPercent } from '@/lib/utils';
import RevenueChart from '@/components/charts/RevenueChart';
import CapexChart from '@/components/charts/CapexChart';
import FCFChart from '@/components/charts/FCFChart';

export default function Results() {
  const { results, saveProject, optimize, loading, set } = useProjectStore();

  const handleExportCSV = () => {
    if (!results) return;

    const headers = ['Период', 'Revenue', 'CAPEX', 'OPEX', 'Tax', 'FCF'];
    const csvContent = [
      headers.join(','),
      ...results.streams.revenue.map((_, index) => [
        index + 1,
        results.streams.revenue[index],
        results.streams.capex[index],
        results.streams.opex[index],
        results.streams.tax[index],
        results.streams.fcf[index]
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'krt-results.csv';
    link.click();
  };

  if (!results) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">
          Результаты не найдены
        </h2>
        <p className="text-gray-600 mb-6">
          Сначала создайте проект и выполните расчёт.
        </p>
        <Button asChild>
          <a href="/project/input">Создать проект</a>
        </Button>
      </div>
    );
  }

  const handleExportJSON = () => {
    const dataStr = JSON.stringify(results, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    const exportFileDefaultName = 'krt-results.json';

    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  const handleSave = () => {
    saveProject();
    // Could show success toast
  };

  const handleOptimize = async () => {
    try {
      await optimize();
      // Success toast could be shown here
    } catch (error) {
      // Error is handled in store
    }
  };


  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Результаты расчёта</h1>
        <div className="flex space-x-2">
          <Button variant="default" onClick={handleOptimize} disabled={loading}>
            {loading ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <Zap className="mr-2 h-4 w-4" />
            )}
            Оптимизировать
          </Button>
          <Button variant="default" asChild>
            <a href="/balance-optimization" className="flex items-center">
              <Building2 className="mr-2 h-4 w-4" />
              Оптимизация площадей (BalanceOptimizer)
            </a>
          </Button>
          <Button variant="outline" onClick={handleSave}>
            Сохранить проект
          </Button>
          <Button variant="outline" onClick={handleExportJSON}>
            <FileText className="mr-2 h-4 w-4" />
            Экспорт JSON
          </Button>
          <Button variant="outline" onClick={handleExportCSV}>
            <FileSpreadsheet className="mr-2 h-4 w-4" />
            Экспорт CSV
          </Button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-600">NPV</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {formatCurrency(results.kpi.npv)}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Чистая приведенная стоимость
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-600">IRR</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              {formatPercent(results.kpi.irr)}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Внутренняя норма доходности
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-600">Payback</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-purple-600">
              {results.kpi.payback_period}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              {results.periodicity === 'quarter' ? 'кварталов' : 'периодов'}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-600">ROI</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              {formatPercent(results.kpi.roi)}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Возврат на инвестиции
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Инфраструктурная обеспеченность */}
      {(results.site_index !== undefined || results.deficits) && (
        <Card>
          <CardHeader>
            <CardTitle>🏗️ Инфраструктурная обеспеченность</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Индекс привлекательности участка */}
              {results.site_index !== undefined && (
                <div className="space-y-2">
                  <h4 className="font-medium text-gray-900">Индекс привлекательности участка</h4>
                  <div className="text-3xl font-bold text-blue-600">
                    {(results.site_index * 100).toFixed(1)}%
                  </div>
                  <p className="text-sm text-gray-500">
                    Комплексная оценка по МАИ (методу анализа иерархий)
                  </p>
                  {/* Визуальный индикатор */}
                  <div className="w-full bg-gray-200 rounded-full h-3 mt-2">
                    <div
                      className={`h-3 rounded-full transition-all duration-500 ${
                        results.site_index >= 0.8 ? 'bg-green-500' :
                        results.site_index >= 0.6 ? 'bg-yellow-500' :
                        results.site_index >= 0.4 ? 'bg-orange-500' : 'bg-red-500'
                      }`}
                      style={{ width: `${results.site_index * 100}%` }}
                    ></div>
                  </div>
                  <div className="flex justify-between text-xs text-gray-500 mt-1">
                    <span>Низкий</span>
                    <span>Средний</span>
                    <span>Высокий</span>
                  </div>
                </div>
              )}

              {/* Дефициты инфраструктуры */}
              {results.deficits && (
                <div className="space-y-2">
                  <h4 className="font-medium text-gray-900">Дефициты инфраструктуры</h4>
                  <div className="space-y-1">
                    {Object.entries(results.deficits).map(([type, deficit]) => (
                      <div key={type} className="flex justify-between items-center">
                        <span className="text-sm capitalize">
                          {type === 'school' ? 'Школы' :
                           type === 'kindergarten' ? 'Детские сады' :
                           type === 'clinic' ? 'Поликлиники' :
                           type === 'park' ? 'Парки' :
                           type === 'metro' ? 'Метро' :
                           type === 'sport' ? 'Спорт' :
                           type === 'retail' ? 'Торговля' : type}
                        </span>
                        <span className={`text-sm font-medium px-2 py-1 rounded ${
                          deficit < 0.3 ? 'bg-green-100 text-green-800' :
                          deficit < 0.7 ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {(deficit * 100).toFixed(0)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Рекомендации */}
            {results.recommendations && results.recommendations.length > 0 && (
              <div className="mt-6 pt-6 border-t">
                <h4 className="font-medium text-gray-900 mb-3">💡 Рекомендации</h4>
                <ul className="space-y-2">
                  {results.recommendations.map((rec, index) => (
                    <li key={index} className="flex items-start space-x-2">
                      <span className="text-blue-500 mt-0.5">•</span>
                      <span className="text-sm text-gray-700">{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Предупреждения */}
            {(results.warnings && results.warnings.length > 0) ||
             (results.infrastructure_warnings && results.infrastructure_warnings.length > 0) ||
             (results.site_warnings && results.site_warnings.length > 0) ? (
              <div className="mt-6 pt-6 border-t">
                <h4 className="font-medium text-amber-900 mb-3 flex items-center">
                  ⚠️ Предупреждения и рекомендации
                </h4>

                {results.warnings && results.warnings.length > 0 && (
                  <div className="mb-4">
                    <h5 className="text-sm font-medium text-gray-700 mb-2">Финансовые предупреждения:</h5>
                    <ul className="space-y-1">
                      {results.warnings.map((warning, index) => (
                        <li key={index} className="flex items-start space-x-2">
                          <span className="text-amber-500 mt-0.5">•</span>
                          <span className="text-sm text-amber-800">{warning}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {results.infrastructure_warnings && results.infrastructure_warnings.length > 0 && (
                  <div className="mb-4">
                    <h5 className="text-sm font-medium text-gray-700 mb-2">Инфраструктурные рекомендации:</h5>
                    <ul className="space-y-1">
                      {results.infrastructure_warnings.map((warning, index) => (
                        <li key={index} className="flex items-start space-x-2">
                          <span className="text-blue-500 mt-0.5">•</span>
                          <span className="text-sm text-blue-800">{warning}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {results.site_warnings && results.site_warnings.length > 0 && (
                  <div className="mb-4">
                    <h5 className="text-sm font-medium text-gray-700 mb-2">Рекомендации по участку:</h5>
                    <ul className="space-y-1">
                      {results.site_warnings.map((warning, index) => (
                        <li key={index} className="flex items-start space-x-2">
                          <span className="text-green-500 mt-0.5">•</span>
                          <span className="text-sm text-green-800">{warning}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ) : null}
          </CardContent>
        </Card>
      )}

      {/* Charts */}
      <Card>
        <CardHeader>
          <CardTitle>📈 Графики</CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="revenue" className="w-full">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="revenue">Выручка</TabsTrigger>
              <TabsTrigger value="capex">CAPEX</TabsTrigger>
              <TabsTrigger value="fcf">FCF</TabsTrigger>
            </TabsList>

            <TabsContent value="revenue" className="mt-6">
              <RevenueChart
                data={results.streams.revenue.map((revenue, index) => ({
                  period: index + 1,
                  revenue
                }))}
              />
            </TabsContent>

            <TabsContent value="capex" className="mt-6">
              <CapexChart
                data={results.streams.capex.map((capex, index) => ({
                  period: index + 1,
                  capex
                }))}
              />
            </TabsContent>

            <TabsContent value="fcf" className="mt-6">
              <FCFChart
                data={results.streams.fcf.map((fcf, index) => ({
                  period: index + 1,
                  fcf
                }))}
              />
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      {/* Data Table */}
      <Card>
        <CardHeader>
          <CardTitle>📊 Таблица потоков</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2 px-4">Период</th>
                  <th className="text-right py-2 px-4">Revenue</th>
                  <th className="text-right py-2 px-4">CAPEX</th>
                  <th className="text-right py-2 px-4">OPEX</th>
                  <th className="text-right py-2 px-4">Tax</th>
                  <th className="text-right py-2 px-4">FCF</th>
                </tr>
              </thead>
              <tbody>
                {results.streams.revenue.map((_, index) => (
                  <tr key={index} className="border-b hover:bg-gray-50">
                    <td className="py-2 px-4">{index + 1}</td>
                    <td className="text-right py-2 px-4">
                      {formatCurrency(results.streams.revenue[index])}
                    </td>
                    <td className="text-right py-2 px-4">
                      {formatCurrency(results.streams.capex[index])}
                    </td>
                    <td className="text-right py-2 px-4">
                      {formatCurrency(results.streams.opex[index])}
                    </td>
                    <td className="text-right py-2 px-4">
                      {formatCurrency(results.streams.tax[index])}
                    </td>
                    <td className={`text-right py-2 px-4 ${
                      results.streams.fcf[index] >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {formatCurrency(results.streams.fcf[index])}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

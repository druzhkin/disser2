// useState not needed in this component
import { useNavigate } from 'react-router-dom';
import { useProjectStore } from '@/store/projectStore';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Loader2, Calculator, Save, RotateCcw } from 'lucide-react';
import SiteForm from '@/components/forms/SiteForm';
import MixForm from '@/components/forms/MixForm';
import PriceForm from '@/components/forms/PriceForm';
import CostForm from '@/components/forms/CostForm';
import CalendarForm from '@/components/forms/CalendarForm';
import FinanceForm from '@/components/forms/FinanceForm';
import AHPWeightsForm from '@/components/forms/AHPWeightsForm';

export default function ProjectInput() {
  const navigate = useNavigate();
  const { calculate, saveProject, reset, loading, error } = useProjectStore();

  const handleCalculate = async () => {
    try {
      await calculate();
      navigate('/project/results');
    } catch (err) {
      // Error handled in store
    }
  };

  const handleSave = () => {
    saveProject();
    // Could show success toast here
  };

  const handleReset = () => {
    if (confirm('Вы уверены, что хотите сбросить все данные?')) {
      reset();
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Новый проект КРТ</h1>
        <div className="flex space-x-2">
          <Button variant="outline" onClick={handleSave}>
            <Save className="mr-2 h-4 w-4" />
            Сохранить
          </Button>
          <Button variant="outline" onClick={handleReset}>
            <RotateCcw className="mr-2 h-4 w-4" />
            Очистить
          </Button>
          <Button onClick={handleCalculate} disabled={loading}>
            {loading ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <Calculator className="mr-2 h-4 w-4" />
            )}
            Рассчитать
          </Button>
        </div>
      </div>

      {error && (
        <Card className="border-red-200 bg-red-50">
          <CardContent className="pt-6">
            <p className="text-red-800">{error}</p>
          </CardContent>
        </Card>
      )}

      <Tabs defaultValue="site" className="w-full">
        <TabsList className="grid w-full grid-cols-7">
          <TabsTrigger value="site">📍 Участок</TabsTrigger>
          <TabsTrigger value="mix">🏠 Структура</TabsTrigger>
          <TabsTrigger value="price">💰 Цены</TabsTrigger>
          <TabsTrigger value="cost">🧱 Затраты</TabsTrigger>
          <TabsTrigger value="calendar">📅 Календарь</TabsTrigger>
          <TabsTrigger value="finance">📊 Финансы</TabsTrigger>
          <TabsTrigger value="ahp">⚖️ МАИ</TabsTrigger>
        </TabsList>

        <TabsContent value="site" className="mt-6">
          <SiteForm />
        </TabsContent>

        <TabsContent value="mix" className="mt-6">
          <MixForm />
        </TabsContent>

        <TabsContent value="price" className="mt-6">
          <PriceForm />
        </TabsContent>

        <TabsContent value="cost" className="mt-6">
          <CostForm />
        </TabsContent>

        <TabsContent value="calendar" className="mt-6">
          <CalendarForm />
        </TabsContent>

        <TabsContent value="finance" className="mt-6">
          <FinanceForm />
        </TabsContent>

        <TabsContent value="ahp" className="mt-6">
          <AHPWeightsForm />
        </TabsContent>
      </Tabs>
    </div>
  );
}

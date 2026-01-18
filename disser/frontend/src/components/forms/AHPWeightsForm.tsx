import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

const ahpSchema = z.object({
  loc: z.number().min(0).max(1, 'Вес должен быть от 0 до 1'),
  attr: z.number().min(0).max(1, 'Вес должен быть от 0 до 1'),
  norm: z.number().min(0).max(1, 'Вес должен быть от 0 до 1'),
}).refine((data) => {
  const total = data.loc + data.attr + data.norm;
  return Math.abs(total - 1.0) <= 0.01; // Допуск 1%
}, {
  message: "Сумма весов должна быть ≈ 1.0 (допуск 1%)",
  path: ["norm"], // Показываем ошибку на последнем поле
});

type AHPFormData = z.infer<typeof ahpSchema>;

export default function AHPWeightsForm() {
  const { ahpWeights, set } = useProjectStore();

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<AHPFormData>({
    resolver: zodResolver(ahpSchema),
    defaultValues: ahpWeights,
  });

  const watchedValues = watch();

  // Вычисляем сумму весов для валидации в реальном времени
  const totalWeight = (watchedValues.loc || 0) + (watchedValues.attr || 0) + (watchedValues.norm || 0);
  const isValidTotal = Math.abs(totalWeight - 1.0) <= 0.01;

  const onSubmit = (data: AHPFormData) => {
    set({ ahpWeights: data });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>⚖️ Весовые коэффициенты МАИ</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Вес локационной привлекательности */}
            <div className="space-y-2">
              <Label htmlFor="loc">Локационная привлекательность *</Label>
              <Input
                id="loc"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('loc', { valueAsNumber: true })}
                placeholder="0.4"
              />
              {errors.loc && (
                <p className="text-sm text-red-600">{errors.loc.message}</p>
              )}
            </div>

            {/* Вес аттрактивности окружения */}
            <div className="space-y-2">
              <Label htmlFor="attr">Аттрактивность окружения *</Label>
              <Input
                id="attr"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('attr', { valueAsNumber: true })}
                placeholder="0.4"
              />
              {errors.attr && (
                <p className="text-sm text-red-600">{errors.attr.message}</p>
              )}
            </div>

            {/* Вес нормативной обеспеченности */}
            <div className="space-y-2">
              <Label htmlFor="norm">Нормативная обеспеченность *</Label>
              <Input
                id="norm"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('norm', { valueAsNumber: true })}
                placeholder="0.2"
              />
              {errors.norm && (
                <p className="text-sm text-red-600">{errors.norm.message}</p>
              )}
            </div>

            {/* Сумма весов */}
            <div className="space-y-2">
              <Label>Сумма весов</Label>
              <div className={`p-2 rounded text-sm ${isValidTotal ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                {totalWeight.toFixed(3)} {isValidTotal ? '✅' : '❌ (должна быть ≈ 1.0)'}
              </div>
            </div>
          </div>

          <div className="bg-blue-50 p-4 rounded-lg">
            <h4 className="font-medium text-blue-900 mb-2">💡 Метод анализа иерархий (МАИ)</h4>
            <ul className="text-sm text-blue-700 space-y-1">
              <li><strong>Локационная привлекательность:</strong> удобство транспортной доступности</li>
              <li><strong>Аттрактивность окружения:</strong> наличие инфраструктуры и сервисов</li>
              <li><strong>Нормативная обеспеченность:</strong> соответствие нормам по инфраструктуре</li>
              <li><strong>Комплексный индекс:</strong> взвешенная сумма всех критериев</li>
            </ul>
          </div>

          <Button type="submit" className="w-full">
            Сохранить весовые коэффициенты
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

const mixSchema = z.object({
  residential_share: z.number().min(0).max(1),
  commercial_share: z.number().min(0).max(1),
  social_share: z.number().min(0).max(1),
  sellable_ratio_res: z.number().min(0).max(1),
  sellable_ratio_com: z.number().min(0).max(1),
  parking_count: z.number().min(0),
  parking_price: z.number().min(0),
}).refine((data) => {
  const total = data.residential_share + data.commercial_share + data.social_share;
  return Math.abs(total - 1.0) <= 0.01; // Допуск 1%
}, {
  message: "Сумма долей должна быть ≈ 1.0 (допуск 1%)",
  path: ["social_share"], // Показываем ошибку на последнем поле
});

type MixFormData = z.infer<typeof mixSchema>;

export default function MixForm() {
  const { request, set } = useProjectStore();

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<MixFormData>({
    resolver: zodResolver(mixSchema),
    defaultValues: request.mix,
  });

  const watchedValues = watch();

  // Вычисляем сумму долей для валидации в реальном времени
  const totalShare = (watchedValues.residential_share || 0) +
                    (watchedValues.commercial_share || 0) +
                    (watchedValues.social_share || 0);

  const isValidTotal = Math.abs(totalShare - 1.0) <= 0.01;

  const onSubmit = (data: MixFormData) => {
    set({ request: { ...request, mix: data } });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>🏗️ Структура застройки</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Доли функций */}
            <div className="space-y-2">
              <Label htmlFor="residential_share">Доля жилой функции *</Label>
              <Input
                id="residential_share"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('residential_share', { valueAsNumber: true })}
                placeholder="0.7"
              />
              {errors.residential_share && (
                <p className="text-sm text-red-600">{errors.residential_share.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="commercial_share">Доля коммерческой функции *</Label>
              <Input
                id="commercial_share"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('commercial_share', { valueAsNumber: true })}
                placeholder="0.2"
              />
              {errors.commercial_share && (
                <p className="text-sm text-red-600">{errors.commercial_share.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="social_share">Доля социальной функции *</Label>
              <Input
                id="social_share"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('social_share', { valueAsNumber: true })}
                placeholder="0.1"
              />
              {errors.social_share && (
                <p className="text-sm text-red-600">{errors.social_share.message}</p>
              )}
            </div>

            {/* Сумма долей */}
            <div className="space-y-2">
              <Label>Сумма долей</Label>
              <div className={`p-2 rounded text-sm ${isValidTotal ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                {totalShare.toFixed(3)} {isValidTotal ? '✅' : '❌ (должна быть ≈ 1.0)'}
              </div>
            </div>

            {/* Коэффициенты продаж */}
            <div className="space-y-2">
              <Label htmlFor="sellable_ratio_res">Коэффициент продаж жилой *</Label>
              <Input
                id="sellable_ratio_res"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('sellable_ratio_res', { valueAsNumber: true })}
                placeholder="1.0"
              />
              {errors.sellable_ratio_res && (
                <p className="text-sm text-red-600">{errors.sellable_ratio_res.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="sellable_ratio_com">Коэффициент продаж коммерческой *</Label>
              <Input
                id="sellable_ratio_com"
                type="number"
                step="0.01"
                min="0"
                max="1"
                {...register('sellable_ratio_com', { valueAsNumber: true })}
                placeholder="0.8"
              />
              {errors.sellable_ratio_com && (
                <p className="text-sm text-red-600">{errors.sellable_ratio_com.message}</p>
              )}
            </div>

            {/* Паркинг */}
            <div className="space-y-2">
              <Label htmlFor="parking_count">Количество машиномест *</Label>
              <Input
                id="parking_count"
                type="number"
                min="0"
                {...register('parking_count', { valueAsNumber: true })}
                placeholder="0"
              />
              {errors.parking_count && (
                <p className="text-sm text-red-600">{errors.parking_count.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="parking_price">Цена машиноместа *</Label>
              <Input
                id="parking_price"
                type="number"
                min="0"
                {...register('parking_price', { valueAsNumber: true })}
                placeholder="2000000"
              />
              {errors.parking_price && (
                <p className="text-sm text-red-600">{errors.parking_price.message}</p>
              )}
            </div>
          </div>

          <Button type="submit" className="w-full">
            Сохранить структуру застройки
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

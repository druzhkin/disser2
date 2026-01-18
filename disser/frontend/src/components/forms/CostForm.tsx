import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

const costSchema = z.object({
  residential_per_m2: z.number().min(0, 'Затраты должны быть положительными'),
  commercial_per_m2: z.number().min(0, 'Затраты должны быть положительными'),
  infra_lump_sum: z.number().min(0, 'Затраты должны быть положительными'),
  land_lump_sum: z.number().min(0, 'Затраты должны быть положительными'),
  soft_cost_pct_of_hard: z.number().min(0).max(1, 'Процент должен быть от 0 до 1'),
  opex_pct_of_revenue: z.number().min(0).max(1, 'Процент должен быть от 0 до 1'),
  opex_fixed_per_period: z.number().min(0, 'Фиксированные затраты должны быть положительными'),
});

type CostFormData = z.infer<typeof costSchema>;

export default function CostForm() {
  const { request, set } = useProjectStore();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<CostFormData>({
    resolver: zodResolver(costSchema),
    defaultValues: request.cost,
  });

  const onSubmit = (data: CostFormData) => {
    set({ request: { ...request, cost: data } });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>💸 Параметры затрат</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Себестоимость строительства */}
            <div className="space-y-2">
              <Label htmlFor="residential_per_m2">Себестоимость жилой м² *</Label>
              <Input
                id="residential_per_m2"
                type="number"
                min="0"
                step="1000"
                {...register('residential_per_m2', { valueAsNumber: true })}
                placeholder="160000"
              />
              {errors.residential_per_m2 && (
                <p className="text-sm text-red-600">{errors.residential_per_m2.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="commercial_per_m2">Себестоимость коммерческой м² *</Label>
              <Input
                id="commercial_per_m2"
                type="number"
                min="0"
                step="1000"
                {...register('commercial_per_m2', { valueAsNumber: true })}
                placeholder="140000"
              />
              {errors.commercial_per_m2 && (
                <p className="text-sm text-red-600">{errors.commercial_per_m2.message}</p>
              )}
            </div>

            {/* Инфраструктура и земля */}
            <div className="space-y-2">
              <Label htmlFor="infra_lump_sum">Инфраструктура (единовременные) *</Label>
              <Input
                id="infra_lump_sum"
                type="number"
                min="0"
                step="1000000"
                {...register('infra_lump_sum', { valueAsNumber: true })}
                placeholder="500000000"
              />
              {errors.infra_lump_sum && (
                <p className="text-sm text-red-600">{errors.infra_lump_sum.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="land_lump_sum">Земля (единовременные) *</Label>
              <Input
                id="land_lump_sum"
                type="number"
                min="0"
                step="1000000"
                {...register('land_lump_sum', { valueAsNumber: true })}
                placeholder="200000000"
              />
              {errors.land_lump_sum && (
                <p className="text-sm text-red-600">{errors.land_lump_sum.message}</p>
              )}
            </div>

            {/* Soft costs */}
            <div className="space-y-2">
              <Label htmlFor="soft_cost_pct_of_hard">Soft costs (% от hard costs) *</Label>
              <Input
                id="soft_cost_pct_of_hard"
                type="number"
                min="0"
                max="1"
                step="0.01"
                {...register('soft_cost_pct_of_hard', { valueAsNumber: true })}
                placeholder="0.05"
              />
              {errors.soft_cost_pct_of_hard && (
                <p className="text-sm text-red-600">{errors.soft_cost_pct_of_hard.message}</p>
              )}
            </div>

            {/* OPEX */}
            <div className="space-y-2">
              <Label htmlFor="opex_pct_of_revenue">OPEX (% от выручки) *</Label>
              <Input
                id="opex_pct_of_revenue"
                type="number"
                min="0"
                max="1"
                step="0.01"
                {...register('opex_pct_of_revenue', { valueAsNumber: true })}
                placeholder="0.02"
              />
              {errors.opex_pct_of_revenue && (
                <p className="text-sm text-red-600">{errors.opex_pct_of_revenue.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="opex_fixed_per_period">OPEX фиксированные за период *</Label>
              <Input
                id="opex_fixed_per_period"
                type="number"
                min="0"
                step="10000"
                {...register('opex_fixed_per_period', { valueAsNumber: true })}
                placeholder="0"
              />
              {errors.opex_fixed_per_period && (
                <p className="text-sm text-red-600">{errors.opex_fixed_per_period.message}</p>
              )}
            </div>
          </div>

          <div className="bg-amber-50 p-4 rounded-lg">
            <h4 className="font-medium text-amber-900 mb-2">💡 Важно</h4>
            <p className="text-sm text-amber-700">
              Все затраты указаны в рублях. Процентные значения вводятся в диапазоне 0-1 (например, 5% = 0.05).
            </p>
          </div>

          <Button type="submit" className="w-full">
            Сохранить параметры затрат
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

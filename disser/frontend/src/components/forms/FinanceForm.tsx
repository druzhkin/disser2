import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Checkbox } from '@/components/ui/checkbox';

const financeSchema = z.object({
  discount_rate: z.number().min(0).max(0.5, 'Ставка дисконта должна быть ≤ 50%'),
  include_tax: z.boolean(),
  tax_profit_pct: z.number().min(0).max(1, 'Налог должен быть от 0 до 1'),
  min_irr_target: z.number().min(0).max(1, 'Целевой IRR должен быть от 0 до 1'),
});

type FinanceFormData = z.infer<typeof financeSchema>;

export default function FinanceForm() {
  const { request, set } = useProjectStore();

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors },
  } = useForm<FinanceFormData>({
    resolver: zodResolver(financeSchema),
    defaultValues: request.finance,
  });

  const include_tax = watch('include_tax');

  const onSubmit = (data: FinanceFormData) => {
    set({ request: { ...request, finance: data } });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>💼 Финансовые параметры</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Ставка дисконтирования */}
            <div className="space-y-2">
              <Label htmlFor="discount_rate">Ставка дисконтирования (%) *</Label>
              <Input
                id="discount_rate"
                type="number"
                min="0"
                max="50"
                step="0.1"
                {...register('discount_rate', { valueAsNumber: true })}
                placeholder="12"
              />
              <p className="text-xs text-gray-500">Вводите в процентах (12 = 12%)</p>
              {errors.discount_rate && (
                <p className="text-sm text-red-600">{errors.discount_rate.message}</p>
              )}
            </div>

            {/* Минимальный IRR */}
            <div className="space-y-2">
              <Label htmlFor="min_irr_target">Минимальный целевой IRR (%) *</Label>
              <Input
                id="min_irr_target"
                type="number"
                min="0"
                max="100"
                step="0.1"
                {...register('min_irr_target', { valueAsNumber: true })}
                placeholder="12"
              />
              <p className="text-xs text-gray-500">Граница принятия инвестиционного решения</p>
              {errors.min_irr_target && (
                <p className="text-sm text-red-600">{errors.min_irr_target.message}</p>
              )}
            </div>

            {/* Налоги */}
            <div className="space-y-4">
              <div className="flex items-center space-x-2">
                <Checkbox
                  id="include_tax"
                  checked={watch('include_tax')}
                  onCheckedChange={(checked) => setValue('include_tax', !!checked)}
                />
                <Label htmlFor="include_tax">Включить налоги</Label>
              </div>

              {include_tax && (
                <div className="space-y-2 ml-6">
                  <Label htmlFor="tax_profit_pct">Налог на прибыль (%)</Label>
                  <Input
                    id="tax_profit_pct"
                    type="number"
                    min="0"
                    max="100"
                    step="0.1"
                    {...register('tax_profit_pct', { valueAsNumber: true })}
                    placeholder="20"
                  />
                  <p className="text-xs text-gray-500">Налог начисляется только на положительную прибыль</p>
                  {errors.tax_profit_pct && (
                    <p className="text-sm text-red-600">{errors.tax_profit_pct.message}</p>
                  )}
                </div>
              )}
            </div>
          </div>

          <div className="bg-green-50 p-4 rounded-lg">
            <h4 className="font-medium text-green-900 mb-2">💡 Финансовые метрики</h4>
            <ul className="text-sm text-green-700 space-y-1">
              <li><strong>NPV:</strong> чистая приведенная стоимость (учитывает временную стоимость денег)</li>
              <li><strong>IRR:</strong> внутренняя норма доходности (ставка, при которой NPV=0)</li>
              <li><strong>Payback:</strong> срок окупаемости (первый период с положительным кумулятивным FCF)</li>
              <li><strong>ROI:</strong> возврат на инвестиции (прибыль / затраты)</li>
            </ul>
          </div>

          <Button type="submit" className="w-full">
            Сохранить финансовые параметры
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

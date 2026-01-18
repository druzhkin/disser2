import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

const calendarSchema = z.object({
  periodicity: z.enum(['month', 'quarter', 'year']),
  horizon_periods: z.number().min(3, 'Горизонт должен быть не менее 3 периодов'),
  sales_profile: z.union([z.enum(['linear', 's_curve', 'frontloaded', 'backloaded']), z.array(z.number().min(0))]),
  capex_profile: z.union([z.enum(['linear', 's_curve', 'frontloaded', 'backloaded']), z.array(z.number().min(0))]),
  collections_lag_periods: z.number().min(0, 'Лаг не может быть отрицательным'),
  costs_start_period: z.number().min(1, 'Старт должен быть не менее 1'),
  sales_start_period: z.number().min(1, 'Старт должен быть не менее 1'),
}).refine((data) => {
  return data.sales_start_period <= data.horizon_periods;
}, {
  message: "Старт продаж не может превышать горизонт планирования",
  path: ["sales_start_period"],
}).refine((data) => {
  return data.costs_start_period <= data.horizon_periods;
}, {
  message: "Старт затрат не может превышать горизонт планирования",
  path: ["costs_start_period"],
});

type CalendarFormData = z.infer<typeof calendarSchema>;

export default function CalendarForm() {
  const { request, set } = useProjectStore();

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors },
  } = useForm<CalendarFormData>({
    resolver: zodResolver(calendarSchema),
    defaultValues: request.calendar,
  });

  const periodicity = watch('periodicity');

  const onSubmit = (data: CalendarFormData) => {
    set({ request: { ...request, calendar: data } });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>📅 Календарные параметры</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Периодичность и горизонт */}
            <div className="space-y-2">
              <Label htmlFor="periodicity">Периодичность *</Label>
              <Select
                value={watch('periodicity')}
                onValueChange={(value: 'month' | 'quarter' | 'year') => setValue('periodicity', value)}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Выберите периодичность" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="month">Месяцы</SelectItem>
                  <SelectItem value="quarter">Кварталы</SelectItem>
                  <SelectItem value="year">Годы</SelectItem>
                </SelectContent>
              </Select>
              {errors.periodicity && (
                <p className="text-sm text-red-600">{errors.periodicity.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="horizon_periods">Горизонт планирования *</Label>
              <Input
                id="horizon_periods"
                type="number"
                min="3"
                {...register('horizon_periods', { valueAsNumber: true })}
                placeholder="20"
              />
              <p className="text-xs text-gray-500">
                {periodicity === 'quarter' ? 'кварталов' :
                 periodicity === 'month' ? 'месяцев' : 'лет'}
              </p>
              {errors.horizon_periods && (
                <p className="text-sm text-red-600">{errors.horizon_periods.message}</p>
              )}
            </div>

            {/* Профили распределения */}
            <div className="space-y-2">
              <Label htmlFor="sales_profile">Профиль продаж *</Label>
              <Select
                value={typeof watch('sales_profile') === 'string' ? watch('sales_profile') as string : 'custom'}
                onValueChange={(value: 'linear' | 's_curve' | 'frontloaded' | 'backloaded') => setValue('sales_profile', value)}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Выберите профиль" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="linear">Линейный</SelectItem>
                  <SelectItem value="s_curve">S-кривая</SelectItem>
                  <SelectItem value="frontloaded">Фронтлоадед</SelectItem>
                  <SelectItem value="backloaded">Бэклоадед</SelectItem>
                </SelectContent>
              </Select>
              {errors.sales_profile && (
                <p className="text-sm text-red-600">{errors.sales_profile.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="capex_profile">Профиль CAPEX *</Label>
              <Select
                value={typeof watch('capex_profile') === 'string' ? watch('capex_profile') as string : 'custom'}
                onValueChange={(value: 'linear' | 's_curve' | 'frontloaded' | 'backloaded') => setValue('capex_profile', value)}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Выберите профиль" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="linear">Линейный</SelectItem>
                  <SelectItem value="s_curve">S-кривая</SelectItem>
                  <SelectItem value="frontloaded">Фронтлоадед</SelectItem>
                  <SelectItem value="backloaded">Бэклоадед</SelectItem>
                </SelectContent>
              </Select>
              {errors.capex_profile && (
                <p className="text-sm text-red-600">{errors.capex_profile.message}</p>
              )}
            </div>

            {/* Лаги и старты */}
            <div className="space-y-2">
              <Label htmlFor="collections_lag_periods">Лаг сбора платежей *</Label>
              <Input
                id="collections_lag_periods"
                type="number"
                min="0"
                {...register('collections_lag_periods', { valueAsNumber: true })}
                placeholder="1"
              />
              {errors.collections_lag_periods && (
                <p className="text-sm text-red-600">{errors.collections_lag_periods.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="costs_start_period">Старт затрат *</Label>
              <Input
                id="costs_start_period"
                type="number"
                min="1"
                {...register('costs_start_period', { valueAsNumber: true })}
                placeholder="1"
              />
              {errors.costs_start_period && (
                <p className="text-sm text-red-600">{errors.costs_start_period.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="sales_start_period">Старт продаж *</Label>
              <Input
                id="sales_start_period"
                type="number"
                min="1"
                {...register('sales_start_period', { valueAsNumber: true })}
                placeholder="5"
              />
              {errors.sales_start_period && (
                <p className="text-sm text-red-600">{errors.sales_start_period.message}</p>
              )}
            </div>
          </div>

          <div className="bg-blue-50 p-4 rounded-lg">
            <h4 className="font-medium text-blue-900 mb-2">💡 Профили распределения</h4>
            <ul className="text-sm text-blue-700 space-y-1">
              <li><strong>Линейный:</strong> равномерное распределение по периодам</li>
              <li><strong>S-кривая:</strong> медленный старт, быстрый рост, медленное завершение</li>
              <li><strong>Фронтлоадед:</strong> основная нагрузка в начале</li>
              <li><strong>Бэклоадед:</strong> основная нагрузка в конце</li>
            </ul>
          </div>

          <Button type="submit" className="w-full">
            Сохранить календарные параметры
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useProjectStore } from '@/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

const priceSchema = z.object({
  residential_per_m2: z.number().min(0, 'Цена должна быть положительной'),
  commercial_per_m2: z.number().min(0, 'Цена должна быть положительной'),
});

type PriceFormData = z.infer<typeof priceSchema>;

export default function PriceForm() {
  const { request, set } = useProjectStore();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<PriceFormData>({
    resolver: zodResolver(priceSchema),
    defaultValues: request.price,
  });

  const onSubmit = (data: PriceFormData) => {
    set({ request: { ...request, price: { ...request.price, ...data } } });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>💰 Ценовые параметры</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="residential_per_m2">Цена жилой м² *</Label>
              <Input
                id="residential_per_m2"
                type="number"
                min="0"
                step="1000"
                {...register('residential_per_m2', { valueAsNumber: true })}
                placeholder="350000"
              />
              {errors.residential_per_m2 && (
                <p className="text-sm text-red-600">{errors.residential_per_m2.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="commercial_per_m2">Цена коммерческой м² *</Label>
              <Input
                id="commercial_per_m2"
                type="number"
                min="0"
                step="1000"
                {...register('commercial_per_m2', { valueAsNumber: true })}
                placeholder="400000"
              />
              {errors.commercial_per_m2 && (
                <p className="text-sm text-red-600">{errors.commercial_per_m2.message}</p>
              )}
            </div>
          </div>

          <div className="bg-blue-50 p-4 rounded-lg">
            <h4 className="font-medium text-blue-900 mb-2">💡 Дополнительные доходы</h4>
            <p className="text-sm text-blue-700">
              Паркинг и другие доходы настраиваются в форме структуры застройки.
              Цены указаны в рублях за квадратный метр.
            </p>
          </div>

          <Button type="submit" className="w-full">
            Сохранить ценовые параметры
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

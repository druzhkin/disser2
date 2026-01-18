import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useEffect } from 'react';
import { useProjectStore } from '../../app/store/projectStore';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

const siteSchema = z.object({
  name: z.string().min(1, 'Название обязательно'),
  address: z.string().min(1, 'Адрес обязателен'),
  cad_number: z.string().min(1, 'Кадастровый номер обязателен'),
  ownership: z.enum(['собственность', 'аренда']),
  area_ga: z.number().min(0.1, 'Площадь должна быть > 0'),
  density_m2_per_ga: z.number().min(1, 'Плотность должна быть > 0'),
  max_floors: z.number().optional(),
});

type SiteFormData = z.infer<typeof siteSchema>;

export default function SiteForm() {
  const { project, setField } = useProjectStore();

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    reset,
    formState: { errors },
  } = useForm<SiteFormData>({
    resolver: zodResolver(siteSchema),
  });

  // Обновляем форму при изменении данных проекта
  useEffect(() => {
    console.log('🔄 SiteForm: обновление данных из store', project.site);
    const formData = {
      name: project.site?.name || '',
      address: project.site?.address || '',
      cad_number: project.site?.cadNumber || '',
      ownership: (project.site?.ownership as 'собственность' | 'аренда') || 'собственность',
      area_ga: project.site?.areaGa || 0,
      density_m2_per_ga: project.site?.densityM2PerHa || 0,
      max_floors: project.site?.maxFloors || undefined,
    };
    console.log('🔄 SiteForm: применяю данные к форме', formData);
    reset(formData);
  }, [project.site, reset]);

  const onSubmit = (data: SiteFormData) => {
    // Преобразуем данные формы в формат project.site
    const siteData = {
      name: data.name,
      address: data.address,
      cadNumber: data.cad_number,
      ownership: data.ownership,
      areaGa: data.area_ga,
      densityM2PerHa: data.density_m2_per_ga,
      maxFloors: data.max_floors,
    };

    // Обновляем каждое поле через setField
    Object.entries(siteData).forEach(([key, value]) => {
      setField('site', key, value);
    });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>📍 Паспорт участка</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="name">Название участка *</Label>
              <Input
                id="name"
                {...register('name')}
                placeholder="Например: Южный порт"
              />
              {errors.name && (
                <p className="text-sm text-red-600">{errors.name.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="cad_number">Кадастровый номер *</Label>
              <Input
                id="cad_number"
                {...register('cad_number')}
                placeholder="77:04:0003006:5823"
              />
              {errors.cad_number && (
                <p className="text-sm text-red-600">{errors.cad_number.message}</p>
              )}
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="address">Адрес *</Label>
            <Input
              id="address"
              {...register('address')}
              placeholder="г. Москва, Южнопортовая, д. 21"
            />
            {errors.address && (
              <p className="text-sm text-red-600">{errors.address.message}</p>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <Label htmlFor="ownership">Форма собственности *</Label>
              <Select
                value={watch('ownership')}
                onValueChange={(value) => setValue('ownership', value as 'собственность' | 'аренда')}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Выберите" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="собственность">Собственность</SelectItem>
                  <SelectItem value="аренда">Аренда</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="area_ga">Площадь участка (га) *</Label>
              <Input
                id="area_ga"
                type="number"
                step="0.1"
                {...register('area_ga', { valueAsNumber: true })}
              />
              {errors.area_ga && (
                <p className="text-sm text-red-600">{errors.area_ga.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="density_m2_per_ga">Плотность (м²/га) *</Label>
              <Input
                id="density_m2_per_ga"
                type="number"
                {...register('density_m2_per_ga', { valueAsNumber: true })}
              />
              {errors.density_m2_per_ga && (
                <p className="text-sm text-red-600">{errors.density_m2_per_ga.message}</p>
              )}
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="max_floors">Максимальная этажность</Label>
            <Input
              id="max_floors"
              type="number"
              {...register('max_floors', { valueAsNumber: true })}
              placeholder="Опционально"
            />
          </div>

          <Button type="submit">Сохранить участок</Button>
        </form>
      </CardContent>
    </Card>
  );
}

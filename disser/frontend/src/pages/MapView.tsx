import { useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMapEvents } from 'react-leaflet';
import { Icon, LatLngTuple } from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { useProjectStore } from '@/store/projectStore';
import { fetchNearby, cadastralLookup } from '@/api/map';
import { NearbyObject } from '@/types/geo';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Loader2, MapPin, Search, Building2, School, Heart, TreePine, Train, Dumbbell, ShoppingBag } from 'lucide-react';

// Фикс для иконок Leaflet в React
delete (Icon.Default.prototype as any)._getIconUrl;
Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Иконки для разных типов объектов
const iconMap: Record<string, Icon> = {
  school: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-blue.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  }),
  kindergarten: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-green.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  }),
  clinic: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  }),
  park: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-orange.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  }),
  metro: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-grey.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  }),
  sport: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-yellow.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  }),
  retail: new Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-violet.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
  })
};

// Иконки для типов объектов (Lucide)
const typeIcons: Record<string, any> = {
  school: School,
  kindergarten: Building2,
  clinic: Heart,
  park: TreePine,
  metro: Train,
  sport: Dumbbell,
  retail: ShoppingBag
};

// Компонент для обработки кликов по карте
function MapClickHandler({ onMapClick }: { onMapClick: (lat: number, lon: number) => void }) {
  useMapEvents({
    click: (e) => {
      onMapClick(e.latlng.lat, e.latlng.lng);
    },
  });
  return null;
}

export default function MapView() {
  const { request, set } = useProjectStore();
  const [cadNumber, setCadNumber] = useState('');
  const [nearbyObjects, setNearbyObjects] = useState<NearbyObject[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Центр карты (Москва по умолчанию)
  const defaultCenter: LatLngTuple = [55.7558, 37.6173];
  const [mapCenter, setMapCenter] = useState<LatLngTuple>(defaultCenter);
  const [selectedPoint, setSelectedPoint] = useState<LatLngTuple | null>(null);

  // Обработчик клика по карте
  const handleMapClick = (lat: number, lon: number) => {
    setSelectedPoint([lat, lon]);
    set({ request: { ...request, site: { ...request.site, lat, lon } } });
  };

  // Поиск кадастрового участка
  const handleCadastralSearch = async () => {
    if (!cadNumber.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const result = await cadastralLookup(cadNumber);
      const { centroid, area_ha } = result;

      // Обновляем центр карты
      setMapCenter([centroid.lat, centroid.lon]);

      // Устанавливаем точку и обновляем данные участка
      setSelectedPoint([centroid.lat, centroid.lon]);
      set({
        request: {
          ...request,
          site: {
            ...request.site,
            cad_number: cadNumber,
            area_ga: area_ha,
            lat: centroid.lat,
            lon: centroid.lon
          }
        }
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка поиска кадастрового участка');
    } finally {
      setLoading(false);
    }
  };

  // Загрузка объектов инфраструктуры
  const handleLoadNearby = async () => {
    if (!selectedPoint) {
      setError('Сначала выберите точку на карте');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const result = await fetchNearby(selectedPoint[0], selectedPoint[1]);
      setNearbyObjects(result.objects);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка загрузки объектов инфраструктуры');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Карта и инфраструктура</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Панель управления */}
        <div className="space-y-4">
          {/* Поиск кадастра */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Search className="mr-2 h-5 w-5" />
                Поиск кадастрового участка
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="cadNumber">Кадастровый номер</Label>
                <Input
                  id="cadNumber"
                  value={cadNumber}
                  onChange={(e) => setCadNumber(e.target.value)}
                  placeholder="77:04:0003006:5823"
                />
              </div>
              <Button
                onClick={handleCadastralSearch}
                disabled={loading || !cadNumber.trim()}
                className="w-full"
              >
                {loading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                Найти участок
              </Button>
            </CardContent>
          </Card>

          {/* Выбранная точка */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <MapPin className="mr-2 h-5 w-5" />
                Выбранная точка
              </CardTitle>
            </CardHeader>
            <CardContent>
              {selectedPoint ? (
                <div className="space-y-2">
                  <div className="text-sm">
                    <span className="font-medium">Координаты:</span><br />
                    {selectedPoint[0].toFixed(6)}, {selectedPoint[1].toFixed(6)}
                  </div>
                  <Button
                    onClick={handleLoadNearby}
                    disabled={loading}
                    className="w-full"
                  >
                    {loading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                    Загрузить окружение
                  </Button>
                </div>
              ) : (
                <p className="text-sm text-gray-500">
                  Кликните по карте, чтобы выбрать точку
                </p>
              )}
            </CardContent>
          </Card>

          {/* Список объектов */}
          {nearbyObjects.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Объекты инфраструктуры</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {nearbyObjects.map((obj) => {
                    const TypeIcon = typeIcons[obj.type] || Building2;
                    return (
                      <div key={obj.id} className="flex items-center space-x-2 p-2 bg-gray-50 rounded">
                        <TypeIcon className="h-4 w-4 text-gray-600" />
                        <div className="flex-1">
                          <div className="text-sm font-medium">{obj.name}</div>
                          <div className="text-xs text-gray-500">
                            {obj.distance_m}m • {obj.type}
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Ошибки */}
          {error && (
            <Card className="border-red-200 bg-red-50">
              <CardContent className="pt-6">
                <p className="text-red-800 text-sm">{error}</p>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Карта */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Интерактивная карта</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-96 w-full">
                <MapContainer
                  center={mapCenter}
                  zoom={13}
                  style={{ height: '100%', width: '100%' }}
                >
                  <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  />

                  <MapClickHandler onMapClick={handleMapClick} />

                  {/* Маркер выбранной точки */}
                  {selectedPoint && (
                    <Marker position={selectedPoint}>
                      <Popup>
                        Выбранная точка<br />
                        {selectedPoint[0].toFixed(6)}, {selectedPoint[1].toFixed(6)}
                      </Popup>
                    </Marker>
                  )}

                  {/* Маркеры объектов инфраструктуры */}
                  {nearbyObjects.map((obj) => (
                    <Marker
                      key={obj.id}
                      position={[obj.lat, obj.lon]}
                      icon={iconMap[obj.type] || new Icon.Default()}
                    >
                      <Popup>
                        <div className="text-center">
                          <strong>{obj.name}</strong><br />
                          Тип: {obj.type}<br />
                          Расстояние: {obj.distance_m}м
                        </div>
                      </Popup>
                    </Marker>
                  ))}
                </MapContainer>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

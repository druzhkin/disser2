
interface MapViewProps {
  lat?: number;
  lng?: number;
  onChange?: (lat: number, lng: number) => void;
}

export default function MapView({ lat, lng, onChange }: MapViewProps) {
  return (
    <div className="w-full h-full bg-gray-200 flex items-center justify-center text-gray-500">
      <div className="text-center">
        <div className="text-4xl mb-4">🗺️</div>
        <h3 className="text-lg font-medium mb-2">Интерактивная карта</h3>
        <p className="text-sm mb-4">
          Координаты: {lat?.toFixed(6) || 'не заданы'}, {lng?.toFixed(6) || 'не заданы'}
        </p>
        <div className="text-xs text-gray-400">
          Для работы карты требуется интеграция с картографическим сервисом (Yandex Maps, Google Maps, OSM)
        </div>
      </div>
    </div>
  );
}

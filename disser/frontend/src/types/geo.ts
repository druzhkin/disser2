// Геолокационные типы для карт и инфраструктуры

export type GeoPoint = {
  lat: number;
  lon: number;
};

export type NearbyObject = {
  id: string;
  type: 'school' | 'kindergarten' | 'clinic' | 'park' | 'metro' | 'sport' | 'retail';
  name: string;
  lat: number;
  lon: number;
  distance_m: number;
};

export type NearbyResponse = {
  objects: NearbyObject[];
};

export type CadastralResponse = {
  polygonGeoJSON: any; // GeoJSON объект
  centroid: GeoPoint;
  area_ha: number;
};

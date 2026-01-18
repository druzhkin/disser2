import client from './client';
import { NearbyResponse, CadastralResponse } from '@/types/geo';

export async function fetchNearby(lat: number, lon: number, radius_m: number = 1500): Promise<NearbyResponse> {
  const response = await client.get<NearbyResponse>('/api/map/nearby', {
    params: { lat, lon, radius_m }
  });
  return response.data;
}

export async function cadastralLookup(cadNumber: string): Promise<CadastralResponse> {
  const response = await client.get<CadastralResponse>('/api/map/cadastral', {
    params: { cad: cadNumber }
  });
  return response.data;
}

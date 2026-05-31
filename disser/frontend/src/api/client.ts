import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { ApiResponse, ApiError } from './types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

const client: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 120 секунд для оптимизации с FM
  headers: {
    'Content-Type': 'application/json',
  },
});

// Перехватчики для обработки ошибок
client.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error) => {
    if (error.response?.status === 422) {
      // Обработка валидационных ошибок
      const validationErrors: ApiError[] = error.response.data.detail || [];
      console.error('Validation errors:', validationErrors);
      throw new Error(validationErrors.map(err => err.message).join('; '));
    } else if (error.response?.status >= 400) {
      const apiError: ApiError = error.response.data;
      throw new Error(apiError.message || 'API Error');
    } else {
      throw new Error(error.message || 'Network Error');
    }
  }
);

export default client;

// API функции
export const api = {
  calculate: async (request: any): Promise<ApiResponse> => {
    const response = await client.post<ApiResponse>('/finance/calc', request);
    return response.data;
  },

  optimize: async (request: any): Promise<any> => {
    const response = await client.post('/finance/optimize', request);
    return response.data;
  },

  // Оптимизация площадей (BalanceOptimizer, формулы 2.20-2.23)
  balanceOptimize: async (params: {
    land_area_ga: number;
    density: number;
    population: number;
    non_residential_ratio?: number;
  }): Promise<any> => {
    const response = await client.post('/optimizer/balance', null, { params });
    return response.data;
  },

  // Экспорт в Excel
  exportExcel: async (params: {
    land_area_ga: number;
    density: number;
    population: number;
    non_residential_ratio?: number;
  }): Promise<Blob> => {
    const response = await client.get('/export/excel', {
      params,
      responseType: 'blob',
    });
    return response.data;
  },

  // Экспорт в PDF
  exportPDF: async (params: {
    land_area_ga: number;
    density: number;
    population: number;
    non_residential_ratio?: number;
  }): Promise<Blob> => {
    const response = await client.get('/export/pdf', {
      params,
      responseType: 'blob',
    });
    return response.data;
  },
};

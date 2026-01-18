import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';
import { ProjectRequest, ApiResponse, SavedProject } from '@/api/types';
import { api } from '@/api/client';

// Дефолтные значения для формы
const defaultRequest: ProjectRequest = {
  site: {
    name: '',
    address: '',
    cad_number: '',
    ownership: 'собственность',
    area_ga: 8.4,
    density_m2_per_ga: 30000,
  },
  mix: {
    residential_share: 0.7,
    commercial_share: 0.2,
    social_share: 0.1,
    sellable_ratio_res: 1.0,
    sellable_ratio_com: 0.8,
    parking_count: 0,
    parking_price: 0,
  },
  price: {
    residential_per_m2: 350000,
    commercial_per_m2: 400000,
    other_items: [],
  },
  cost: {
    residential_per_m2: 160000,
    commercial_per_m2: 140000,
    infra_lump_sum: 500000000,
    land_lump_sum: 200000000,
    soft_cost_pct_of_hard: 0.05,
    opex_pct_of_revenue: 0.02,
    opex_fixed_per_period: 0,
  },
  calendar: {
    periodicity: 'quarter',
    horizon_periods: 20,
    sales_profile: 's_curve',
    capex_profile: 'frontloaded',
    collections_lag_periods: 1,
    costs_start_period: 1,
    sales_start_period: 5,
  },
  finance: {
    discount_rate: 0.12,
    include_tax: false,
    tax_profit_pct: 0.0,
  },
};

interface ProjectStore {
  // Состояние
  request: ProjectRequest;
  results: ApiResponse | null;
  loading: boolean;
  error: string | null;
  ahpWeights: { loc: number; attr: number; norm: number };

  // Actions
  set: (partial: Partial<ProjectStore>) => void;
  reset: () => void;
  calculate: () => Promise<void>;
  optimize: () => Promise<void>;

  // Persistence
  saveProject: () => void;
  loadProject: (id: string) => void;
  getSavedProjects: () => SavedProject[];
  deleteProject: (id: string) => void;
}

export const useProjectStore = create<ProjectStore>()(
  devtools(
    persist(
      (set, get) => ({
        // Initial state
        request: defaultRequest,
        results: null,
        loading: false,
        error: null,
        ahpWeights: { loc: 0.4, attr: 0.4, norm: 0.2 },

        // Actions
        set: (partial) => set(partial),

        reset: () =>
          set({
            request: defaultRequest,
            results: null,
            loading: false,
            error: null,
            ahpWeights: { loc: 0.4, attr: 0.4, norm: 0.2 },
          }),

        calculate: async () => {
          const { request } = get();
          set({ loading: true, error: null });

          try {
            const results = await api.calculate(request);
            set({ results, loading: false });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : 'Unknown error',
              loading: false,
            });
          }
        },

        optimize: async () => {
          const { request } = get();
          set({ loading: true, error: null });

          try {
            const results = await api.optimize(request);
            set({ results, loading: false });

            // Обновляем request оптимальными параметрами
            if (results.optimization_status === 'success' && results.optimal_parameters) {
              set({
                request: {
                  ...request,
                  mix: {
                    ...request.mix,
                    residential_share: results.optimal_parameters.residential_share,
                    commercial_share: results.optimal_parameters.commercial_share,
                    social_share: results.optimal_parameters.social_share,
                    sellable_ratio_res: results.optimal_parameters.sellable_ratio_res,
                    sellable_ratio_com: results.optimal_parameters.sellable_ratio_com,
                  },
                  price: {
                    ...request.price,
                    residential_per_m2: results.optimal_parameters.price_res_per_m2,
                    commercial_per_m2: results.optimal_parameters.price_com_per_m2,
                  },
                }
              });
            }
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : 'Unknown error',
              loading: false,
            });
          }
        },

        // Persistence functions
        saveProject: () => {
          const { request, results } = get();
          if (!results) return;

          const projects = get().getSavedProjects();
          const newProject: SavedProject = {
            id: Date.now().toString(),
            name: request.site.name || `Проект ${new Date().toLocaleDateString()}`,
            date: new Date().toISOString(),
            irr: results.kpi.irr,
            npv: results.kpi.npv,
            data: request,
          };

          projects.push(newProject);
          localStorage.setItem('krt-projects', JSON.stringify(projects));
        },

        loadProject: (id) => {
          const projects = get().getSavedProjects();
          const project = projects.find(p => p.id === id);
          if (project) {
            set({ request: project.data, results: null });
          }
        },

        getSavedProjects: () => {
          try {
            return JSON.parse(localStorage.getItem('krt-projects') || '[]');
          } catch {
            return [];
          }
        },

        deleteProject: (id) => {
          const projects = get().getSavedProjects().filter(p => p.id !== id);
          localStorage.setItem('krt-projects', JSON.stringify(projects));
        },
      }),
      {
        name: 'krt-project-store',
        partialize: (state) => ({
          request: state.request,
          results: state.results,
          ahpWeights: state.ahpWeights,
        }),
      }
    ),
    { name: 'project-store' }
  )
);

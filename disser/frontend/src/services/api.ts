// src/services/api.ts

import axios from "axios";
import type {
  ProjectInput, FinanceResult, OptimizeRequest, OptimizeResult,
  AHPResult, OntologyGraph, SitePassport, UUID
} from "./contracts";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8001/api",
  timeout: 120000, // 120 секунд для оптимизации с FM
});

// let logBuffer: any[] = []; // временно, до полноценного logStore

// Mock функции для тестирования
function getMockFinanceResult(): FinanceResult {
  return {
    kpi: {
      npv: 150000000,
      irrAnnual: 0.15,
      paybackQuarters: 8,
      roiPct: 25.0
    },
    cashflow: [
      { period: 1, revenue: 10000000, capex: 50000000, opex: 1000000, tax: 2000000, fcf: -37000000 },
      { period: 2, revenue: 15000000, capex: 20000000, opex: 1500000, tax: 3000000, fcf: -8500000 },
      { period: 3, revenue: 20000000, capex: 10000000, opex: 2000000, tax: 4000000, fcf: 4000000 },
    ],
    aggregates: {
      revenue_total: 95000000,
      capex_total: 145000000,
      delta_housing: 0,
      delta_infra: 0
    },
    validation: { status: "mock_validation" },
    warnings: ["Это тестовые данные"]
  };
}

function getMockOntologyResult() {
  return {
    deficitIndex: 0.75,
    details: [
      { type: "transport", deficit: 0.8, description: "Недостаточная транспортная доступность" },
      { type: "social", deficit: 0.6, description: "Дефицит социальных объектов" },
      { type: "commerce", deficit: 0.7, description: "Недостаток торговой инфраструктуры" }
    ]
  };
}

// function addLog(entry: any) {
//   logBuffer.push(entry);
//   if (logBuffer.length > 200) logBuffer.shift();
//   sessionStorage.setItem("apiLogs", JSON.stringify(logBuffer));
// }

export function getLogs(): any[] {
  try { return JSON.parse(sessionStorage.getItem("apiLogs") || "[]"); }
  catch { return []; }
}

api.interceptors.request.use((c) => {
  console.log("➡️ API", c.method?.toUpperCase(), c.baseURL + (c.url || ""), c.data);
  return c;
});

api.interceptors.response.use(
  (r) => {
    console.log("✅ API", r.config.url, r.status, r.data);
    return r;
  },
  (err) => {
    console.error("❌ API", err?.config?.url, err?.response?.status, err?.response?.data || err.message);
    return Promise.reject(err);
  }
);

export async function postFinanceCalc(payload: ProjectInput): Promise<FinanceResult> {
  const { data } = await api.post<FinanceResult>("/finance/calc", payload);
  return data;
}

export async function postFinanceQuarterly(_payload: any): Promise<FinanceResult> {
  // Имитация задержки API
  await new Promise(resolve => setTimeout(resolve, 1000));
  console.log("Using mock finance API");
  return getMockFinanceResult();
}

export async function postFinanceOptimize(req: OptimizeRequest): Promise<OptimizeResult> {
  const { data } = await api.post<OptimizeResult>("/finance/optimize", req);
  return data;
}

export async function postAHPAnalyze(body: any): Promise<AHPResult> {
  const { data } = await api.post<AHPResult>("/ahp/analyze", body);
  return data;
}

export async function getOntologyGraph(): Promise<OntologyGraph> {
  const { data } = await api.get<OntologyGraph>("/ontology/graph");
  return data;
}

export async function postOntologyAnalyze(_site: SitePassport): Promise<{deficitIndex:number; details:any[]}> {
  // Имитация задержки API
  await new Promise(resolve => setTimeout(resolve, 800));
  console.log("Using mock ontology API");
  return getMockOntologyResult();
}

export async function safeCalcFinance(project: any) {
  try {
    const res = await api.post("/finance/calc", project);
    return res.data;
  } catch (error) {
    console.warn("Backend unavailable, using mock result");
    return {
      status: "ok",
      data: {
        irr: 0.149,
        npv: 124_000_000,
        delta_infra: 0,  // Mock не знает реальных данных
        delta_housing: 0,
      },
    };
  }
}

export async function uploadFile(fd: FormData): Promise<{fileId: UUID; type: string}> {
  const { data } = await api.post("/files/upload", fd, { headers: { "Content-Type": "multipart/form-data" }});
  return data;
}

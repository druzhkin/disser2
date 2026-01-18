# Архитектура REST API

## Общая структура

```mermaid
graph LR
    subgraph Client["Frontend Client"]
        UI[UI Components]
    end

    subgraph API["FastAPI Backend - 50+ Endpoints"]
        Router1["/api/optimizer/*"]
        Router2["/api/fm/*"]
        Router3["/api/tep/*"]
        Router4["/api/social/*"]
        Router5["/api/ontology/*"]
        Router6["/api/export/*"]
    end

    subgraph Services["Business Logic"]
        BalanceOpt["BalanceOptimizer"]
        FinModel["ReconstructedFinancialModel"]
        TepCalc["TepCalculator"]
        SocialFx["SocialFx Calculator"]
        Ontology["KRTOntology"]
        Export["Export Service"]
    end

    subgraph Data["Data Layer"]
        DB1["PostgreSQL"]
        DB2["Neo4j"]
        Files["Excel Files"]
    end

    UI -->|HTTP/REST| Router1
    UI -->|HTTP/REST| Router2
    UI -->|HTTP/REST| Router3
    UI -->|HTTP/REST| Router4
    UI -->|HTTP/REST| Router5
    UI -->|HTTP/REST| Router6

    Router1 --> BalanceOpt
    Router2 --> FinModel
    Router3 --> TepCalc
    Router4 --> SocialFx
    Router5 --> Ontology
    Router6 --> Export

    BalanceOpt --> DB1
    FinModel --> Files
    Ontology --> DB2
    Export --> DB1

    style API fill:#e6f3ff
    style Services fill:#fff4e6
    style Data fill:#f0f0f0
```

## API Endpoints

### 1. Оптимизатор (/api/optimizer/*)

```http
POST /api/optimizer/balance
Content-Type: application/json

{
  "area_ha": 2.28,
  "population": 5000,
  "density": 2.5,
  "residential_share": 0.80,
  "commercial_share": 0.15,
  "use_financial_model": true
}

Response: 200 OK
{
  "baseline": {...},
  "optimized": {...},
  "improvement": {...},
  "recommendations": [...]
}
```

### 2. Финансовая модель (/api/fm/*)

```http
GET /api/fm/full
Response: 200 OK
{
  "timeline": {...},
  "revenue": {...},
  "capex": {...},
  "kpi": {...}
}

GET /api/fm/kpi
Response: 200 OK
{
  "npv": 2745916544,
  "irr": 0.0257,
  "llcr": 1.201,
  "net_profit": 5871157253
}

GET /api/fm/validate
Response: 200 OK
{
  "status": "passed",
  "max_error": 0.91,
  "kpi": {...},
  "time_series": {...},
  "critical_blocks": {...}
}
```

### 3. ТЭП (/api/tep/*)

```http
POST /api/tep/calculate
Content-Type: application/json

{
  "area_ha": 2.28,
  "population": 5000,
  "density": 2.5
}

Response: 200 OK
{
  "housing_area": 90000,
  "kindergarten_places": 300,
  "school_places": 585,
  "medical_area": 125,
  "retail_area": 1400,
  "parking_places": 456
}
```

### 4. Социальные эффекты (/api/social/*)

```http
POST /api/social/calculate
Content-Type: application/json

{
  "housing_area": 90000,
  "kindergarten_places": 300,
  "school_places": 585,
  "medical_area": 125,
  "retail_area": 1400,
  "parking_places": 456
}

Response: 200 OK
{
  "f_social": 0.87,
  "components": {
    "education": 0.92,
    "healthcare": 0.85,
    "retail": 0.88,
    "parking": 0.79
  }
}
```

### 5. Онтология (/api/ontology/*)

```http
GET /api/ontology/health
Response: 200 OK
{
  "status": "healthy",
  "neo4j_available": true,
  "message": "Neo4j is available"
}

POST /api/ontology/initialize
Response: 200 OK
{
  "status": "success",
  "nodes_created": 30,
  "message": "Ontology initialized with 30 nodes"
}

GET /api/ontology/criteria
Response: 200 OK
{
  "criteria": [
    {
      "id": "investment_attractiveness",
      "name": "Инвестиционная привлекательность",
      "weight": 1.0,
      "children": [...]
    }
  ]
}

GET /api/ontology/weights
Response: 200 OK
{
  "weights": {
    "location": 0.25,
    "infrastructure": 0.20,
    ...
  }
}
```

### 6. Экспорт (/api/export/*)

```http
GET /api/export/excel?optimization_id=123
Response: 200 OK (application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)
[Binary Excel file content]

GET /api/export/pdf?optimization_id=123
Response: 200 OK (application/pdf)
[Binary PDF file content]
```

## Коды ответов

| Код | Описание |
|-----|---------|
| 200 | OK - запрос успешен |
| 400 | Bad Request - ошибка валидации параметров |
| 404 | Not Found - ресурс не найден |
| 500 | Internal Server Error - ошибка сервера |
| 503 | Service Unavailable - БД недоступна |

## Аутентификация

Текущая версия без аутентификации (разработка).

Для продакшена рекомендуется:
- JWT токены
- OAuth2
- API ключи

## Рейт лимитирование

Не реализовано в текущей версии.

Рекомендуется для продакшена:
- 1000 запросов/час на IP
- 100 запросов/сек на пик

## CORS

Настроена для локальной разработки:
```
Allow-Origin: http://localhost:3000
Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Allow-Headers: Content-Type, Authorization
```

## Документация

Swagger UI: `http://localhost:8000/docs`
ReDoc UI: `http://localhost:8000/redoc`

## Версионирование API

Текущая версия: **v1**

Маршруты: `/api/...` (без явной версии)

Рекомендуется для будущих версий:
- `/api/v1/...`
- `/api/v2/...`

## Интеграция с frontend

```typescript
// API Client
const apiClient = new ApiClient({
  baseUrl: 'http://localhost:8000',
  timeout: 30000
});

// Оптимизация
const result = await apiClient.post('/api/optimizer/balance', {
  area_ha: 2.28,
  population: 5000,
  density: 2.5,
  use_financial_model: true
});

// Финмодель
const kpi = await apiClient.get('/api/fm/kpi');

// Онтология
const criteria = await apiClient.get('/api/ontology/criteria');
```


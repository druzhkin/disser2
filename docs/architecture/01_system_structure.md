# Архитектура системы

## Общая структура

```mermaid
graph TB
    subgraph Frontend["Frontend (React + TypeScript)"]
        UI[User Interface]
        Components[Components]
        API_Client[API Client]
    end

    subgraph Backend["Backend (Python + FastAPI)"]
        API[REST API Layer]
        Business[Business Logic]
        Data[Data Layer]
    end

    subgraph Databases["Databases"]
        Postgres[(PostgreSQL)]
        Neo4j[(Neo4j Graph)]
    end

    UI --> Components
    Components --> API_Client
    API_Client -->|HTTP/REST| API

    API --> Business
    Business --> Data
    Data --> Postgres
    Business --> Neo4j

    style Frontend fill:#e1f5ff
    style Backend fill:#fff4e1
    style Databases fill:#f0f0f0
```

## Описание компонентов

- **Frontend:** React + TypeScript, Datta Able шаблон, современный UI
- **Backend:** Python 3.11, FastAPI, асинхронность, 50+ endpoints
- **Databases:** PostgreSQL (реляционные данные), Neo4j (онтология и графовые данные)

## Технический стек

### Frontend
- React 18+
- TypeScript
- React Router
- Lucide React (иконки)
- Tailwind CSS

### Backend
- FastAPI
- SQLAlchemy ORM
- Pydantic (валидация)
- Neo4j Python Driver
- openpyxl (Excel парсинг)

### Databases
- PostgreSQL 14+
- Neo4j 5+

## Коммуникация

- Frontend → Backend: HTTP REST
- Backend → Postgres: SQL
- Backend → Neo4j: Bolt протокол
- Swagger UI: http://localhost:8000/docs


# Ссылки для экспорта

## Прямой доступ к API экспорта

### Excel (скачать)
```
http://localhost:8001/api/export/excel?land_area_ga=12.5&density=2.5&population=6250&non_residential_ratio=0.15
```

### PDF (скачать)
```
http://localhost:8001/api/export/pdf?land_area_ga=12.5&density=2.5&population=6250&non_residential_ratio=0.15
```

## Важно

- Используй **порт 8001** (Backend), не 5174 (Frontend)
- Или нажми кнопки "Скачать Excel/PDF" в UI
- Frontend на 5174 - это React Router, он не обрабатывает /api/*


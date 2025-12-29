Тестовое задание для стажёра QA Авито
Этот проект содержит автоматизированные тесты для API микросервиса объявлений Авито.

Что тестируем
API имеет 4 ручки:

POST /advertisements - создать объявление

GET /advertisements/{id} - получить объявление по ID

GET /advertisements?sellerID={id} - получить все объявления продавца

GET /advertisements/{id}/statistics - получить статистику
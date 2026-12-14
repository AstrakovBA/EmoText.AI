# Диаграмма компонентов

![components](imgs/components.png)

## Код диаграммы

```
@startuml
title UML-диаграмма компонентов — Emotext.AI (модульный монолит, MVC)

skinparam componentStyle uml2
skinparam linetype ortho
skinparam packageStyle rectangle
skinparam component {
  BackgroundColor #FDFDFD
  BorderColor #333333
}
skinparam database {
  BackgroundColor #F4F4F4
  BorderColor #333333
}
skinparam cloud {
  BackgroundColor #F0F6FF
  BorderColor #333333
}

' =====================
' Внешние акторы и системы
' =====================
actor "Пользователь\n(браузер)" as User

cloud "GigaChat API\n(внешняя LLM)" as GigaChat
database "PostgreSQL\n(контейнер db)" as DB

' =====================
' Docker Compose (граница развёртывания)
' =====================
package "Docker Compose: Emotext.AI" {

  ' =====================
  ' BACKEND — модульный монолит
  ' =====================
  package "Backend (FastAPI, один сервис / один контейнер)" {

    ' ---------- VIEW (UI) ----------
    package "View / UI (MVC: View)" {
      component "SPA / HTML+JS\n(основной экран)" as UI_Main
      component "Панель анализа\n(эмоция + цвет)" as UI_Analysis
      component "Drawer истории\n(временные метки)" as UI_History
      component "Поле переформулировки\n+ копирование" as UI_Reform
      component "Статик-ассеты\n(CSS, иконки)" as UI_Assets
    }

    ' ---------- CONTROLLER (API) ----------
    package "Controller / API (MVC: Controller)" {
      component "REST-контроллеры\n/chat, /analyze,\n/reformulate,\n/sessions" as API_Ctrl
      component "Валидация запросов\n(Pydantic-схемы)" as API_Val
      component "Обработка ошибок\n(exception handlers)" as API_Err
      component "Healthcheck\n/health" as API_Health
    }

    ' ---------- MODEL (домен + данные) ----------
    package "Model / Домен (MVC: Model)" {
      component "EmotionService\n(анализ эмоции)" as Svc_Emotion
      component "ReformulationService\n(переформулировка)" as Svc_Reform
      component "EmotionDictionary\n(фиксированный словарь\n+ палитра цветов)" as Svc_Dict
      component "PromptBuilder\n(структурированные\nпромпты)" as Svc_Prompt
      component "SessionService\n(история запросов)" as Svc_Session
    }

    ' ---------- Инфраструктурные адаптеры ----------
    package "Инфраструктура (адаптеры)" {
      component "GigaChatClient\n(async, retry, timeout)" as Inf_LLM
      component "Repositories\n(SQLAlchemy / asyncpg)" as Inf_Repo
      component "Migrations\n(Alembic)" as Inf_Migr
      component "Config / Env\n(секреты, настройки)" as Inf_Cfg
      component "Logging" as Inf_Log
    }
  }

  ' =====================
  ' FRONTEND-граница (статика, отдаётся тем же сервисом)
  ' =====================
  package "Frontend (статика, раздаётся backend)" {
    component "Статический веб-клиент\n(браузер)" as FE
  }
}

' =====================
' Связи: Пользователь ↔ UI
' =====================
User --> FE : HTTP(S)
FE --> UI_Main
UI_Main --> UI_Analysis
UI_Main --> UI_History
UI_Main --> UI_Reform
UI_Main --> UI_Assets

' =====================
' Связи: UI ↔ API (Controller)
' =====================
UI_Main     --> API_Ctrl : JSON / REST
UI_Analysis --> API_Ctrl : JSON / REST
UI_History  --> API_Ctrl : JSON / REST
UI_Reform   --> API_Ctrl : JSON / REST

' =====================
' Связи внутри Controller
' =====================
API_Ctrl --> API_Val
API_Ctrl --> API_Err
API_Health --> Inf_Cfg
API_Err --> Inf_Log

' =====================
' Связи: Controller → Model (сервисы)
' =====================
API_Ctrl --> Svc_Emotion
API_Ctrl --> Svc_Reform
API_Ctrl --> Svc_Session

' =====================
' Связи внутри Model
' =====================
Svc_Emotion --> Svc_Dict
Svc_Emotion --> Svc_Prompt
Svc_Reform  --> Svc_Dict
Svc_Reform  --> Svc_Prompt
Svc_Session --> Inf_Repo

' =====================
' Связи: Model → Инфраструктура
' =====================
Svc_Emotion --> Inf_LLM
Svc_Reform  --> Inf_LLM
Inf_LLM     --> Inf_Cfg
Inf_Repo    --> Inf_Cfg
Inf_Migr    --> DB
Inf_Repo    --> DB
Inf_LLM     --> Inf_Log
Svc_Emotion --> Inf_Log
Svc_Reform  --> Inf_Log

' =====================
' Внешние связи
' =====================
Inf_LLM --> GigaChat : HTTPS / JSON
DB       <-- Inf_Repo  : SQL
DB       <-- Inf_Migr  : SQL (DDL)

@enduml
```

## Пояснения к диаграмме

- Граница развёртывания Docker Compose: Emotext.AI содержит один сервис `backend` и один сервис `db` — это подчёркивает модульный монолит, а не микросервисы.

- MVC-слои выделены отдельными пакетами: View / UI, Controller / API, Model / Домен. Связи идут строго сверху вниз: UI → Controller → Model → инфраструктура.

- `EmotionDictionary` вынесен в отдельный компонент — это требование «без рандома от ИИ»: LLM возвращает метку, а маппинг на словарь и палитру выполняет детерминированный сервис.

- `GigaChatClient` инкапсулирует retry/timeout/fallback — это отражено в примечании и соответствует НФТ-02.

- `/health` связан с Docker HEALTHCHECK — соответствует ФТ-10 и требованию к развёртыванию.

- Статика frontend раздаётся тем же сервисом — это допустимо для модульного монолита и упрощает `docker compose up`; при необходимости её можно выделить в отдельный nginx-контейнер без изменения архитектурного паттерна.
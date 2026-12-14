# ER-диаграмма базы данных

![ER](imgs/ER.png)

## Код диаграммы

```
@startuml
title ER-диаграмма БД

skinparam linetype ortho
skinparam class {
  BackgroundColor #FDFDFD
  BorderColor #333333
}
hide circle
hide methods

entity "sessions" as sessions {
  * id : UUID <<PK>>
  --
  started_at : TIMESTAMPTZ
  ended_at : TIMESTAMPTZ
  client_ip : INET
  user_agent : TEXT
  created_at : TIMESTAMPTZ
  updated_at : TIMESTAMPTZ
}

entity "messages" as messages {
  * id : BIGSERIAL <<PK>>
  --
  * session_id : UUID <<FK>>
  role : ENUM('user','assistant','system')
  content : TEXT
  char_count : INT
  created_at : TIMESTAMPTZ
}

entity "analyses" as analyses {
  * id : BIGSERIAL <<PK>>
  --
  * message_id : BIGINT <<FK>>
  * emotion_code : VARCHAR(32) <<FK>>
  intensity : NUMERIC(3,2)
  confidence : NUMERIC(3,2)
  rationale : TEXT
  model_name : VARCHAR(64)
  latency_ms : INT
  raw_response : JSONB
  status : ENUM('ok','fallback','error')
  created_at : TIMESTAMPTZ
}

entity "reformulations" as reformulations {
  * id : BIGSERIAL <<PK>>
  --
  * analysis_id : BIGINT <<FK>>
  content : TEXT
  char_count : INT
  model_name : VARCHAR(64)
  latency_ms : INT
  is_copied : BOOLEAN
  created_at : TIMESTAMPTZ
}

entity "emotions" as emotions {
  * code : VARCHAR(32) <<PK>>
  --
  label_ru : VARCHAR(64)
  label_en : VARCHAR(64)
  color_hex : CHAR(7)
  sort_order : INT
  is_active : BOOLEAN
  description : TEXT
}

sessions ||--o{ messages : "1 : N"
messages ||--o| analyses : "1 : 0..1"
analyses }o--|| emotions : "N : 1"
analyses ||--o{ reformulations : "1 : 0..N"

@enduml
```
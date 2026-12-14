# Emotext.AI

Emotext.AI анализирует эмоциональный тон текстового сообщения с помощью GigaChat и предлагает более бережную формулировку. Приложение включает историю запросов, фиксированный словарь эмоций и веб-интерфейс на FastAPI.

## Запуск сервера

1. Создайте файл настроек:

   ```powershell
   Copy-Item .env.example .env
   ```

2. В `.env` укажите `GIGACHAT_CREDENTIALS` и замените `POSTGRES_PASSWORD` на надёжный пароль.
3. Запустите backend и PostgreSQL:

   ```sh
   docker compose up --build
   ```

Откройте приложение по адресу <http://localhost:8000>, интерактивную документацию API — <http://localhost:8000/docs>. Для остановки нажмите `Ctrl+C` или выполните `docker compose down`.

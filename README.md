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

Откройте приложение по адресу <http://localhost:8008>, интерактивную документацию API — <http://localhost:8008/docs>. В Compose порт контейнера `8000` публикуется на host-порт `8008` по умолчанию. Для остановки нажмите `Ctrl+C` или выполните `docker compose down` (данные базы в volume сохранятся).

## Если запуск не удался

- `.env` должен находиться в корне проекта рядом с `docker-compose.yml`. Compose передаёт переменные из него backend-контейнеру; если файла нет, запуск завершится с ошибкой. После изменения `.env` перезапустите сервис: `docker compose up -d --force-recreate backend`.
- Ошибка `Bind for 0.0.0.0:8008 failed: port is already allocated` означает, что порт занят другим процессом или контейнером. Остановите предыдущий экземпляр этого приложения (`docker compose down`) либо задайте свободный порт, например `APP_PORT=8001` в `.env`, и откройте <http://localhost:8001>.
- Чтобы проверить, передались ли credentials, не показывая само значение, выполните: `docker compose exec backend python -c "import os; print(bool(os.getenv('GIGACHAT_CREDENTIALS')))"`. `True` означает, что переменная доступна backend-контейнеру.
- Если запрос к GigaChat завершается ошибкой TLS о недоверенном сертификате, не отключайте проверку сертификатов. Получите PEM-сертификат корневого CA у доверенного администратора сети, сохраните его в `certs/gigachat-ca.pem` и задайте `GIGACHAT_CA_BUNDLE=/certs/gigachat-ca.pem` в `.env`, затем пересоздайте backend-контейнер.

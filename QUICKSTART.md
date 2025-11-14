# 🚀 Быстрый старт Julius AI CSV Agent

## За 5 минут от нуля до работающей системы!

### Шаг 1: Получите OpenRouter API ключ

1. Зарегистрируйтесь на [OpenRouter.ai](https://openrouter.ai/)
2. Пополните баланс ($5-10 для начала)
3. Создайте API ключ в разделе [Keys](https://openrouter.ai/keys)

### Шаг 2: Клонируйте репозиторий

```bash
git clone <your-repo-url>
cd julius-ai-csv-agent
```

### Шаг 3: Настройте окружение

```bash
# Скопируйте пример конфигурации
cp backend/.env.example backend/.env

# Сгенерируйте секретный ключ
openssl rand -hex 32
```

Отредактируйте `backend/.env`:

```bash
# Вставьте ваш OpenRouter API ключ
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxx

# Вставьте сгенерированный секретный ключ
SECRET_KEY=ваш_сгенерированный_ключ

# Остальное можно оставить по умолчанию для теста
```

### Шаг 4: Создайте .env для Docker

```bash
cat > .env << EOF
DB_PASSWORD=changeme123
OPENROUTER_API_KEY=ваш_openrouter_ключ
SECRET_KEY=ваш_секретный_ключ
CORS_ORIGINS=http://localhost:3000
EOF
```

### Шаг 5: Запустите приложение

```bash
# Запустите Docker Compose
docker-compose up -d

# Подождите 10-15 секунд, пока все запустится
# Проверьте статус
docker-compose ps
```

Все 3 контейнера должны быть "Up":
- julius_postgres
- julius_redis
- julius_backend

### Шаг 6: Инициализируйте базу данных

```bash
docker-compose exec backend python init_db.py
```

Должно вывести: "Database initialized successfully!"

### Шаг 7: Создайте тестового пользователя

```bash
docker-compose exec backend python scripts/create_test_user.py
```

**Учетные данные для теста:**
- Email: `test@example.com`
- Password: `test123`

### Шаг 8: Проверьте работу

```bash
# Проверьте health endpoint
curl http://localhost:8000/health

# Должно вернуть: {"status":"healthy"}
```

### Шаг 9: Протестируйте API (опционально)

```bash
docker-compose exec backend python scripts/test_api.py
```

Этот скрипт:
1. Зарегистрирует тестового пользователя
2. Войдет в систему
3. Загрузит тестовый CSV
4. Создаст чат
5. Выполнит анализ данных

### Шаг 10: Откройте документацию API

Откройте в браузере: http://localhost:8000/docs

Вы увидите Swagger UI с документацией всех endpoints!

---

## 🎉 Готово! Что дальше?

### Протестируйте API вручную через Swagger

1. Откройте http://localhost:8000/docs
2. Нажмите "Authorize" (зеленая кнопка замка)
3. Войдите с учетными данными:
   - Email: `test@example.com`
   - Password: `test123`
4. Попробуйте endpoints:
   - `POST /api/files/upload` - загрузите CSV
   - `POST /api/chats/` - создайте чат
   - `POST /api/chats/analyze` - отправьте запрос на анализ

### Создайте Frontend с Lovable

Используйте промпт из файла `docs/LOVABLE_PROMPT.md`:

1. Зарегистрируйтесь на [Lovable.dev](https://lovable.dev/)
2. Создайте новый проект
3. Скопируйте весь текст из `docs/LOVABLE_PROMPT.md`
4. Вставьте в Lovable
5. Дождитесь генерации приложения
6. Настройте VITE_API_URL на http://localhost:8000

### Разверните на Digital Ocean

Следуйте подробной инструкции:
```
deployment/DIGITAL_OCEAN_DEPLOYMENT.md
```

---

## 📊 Примеры запросов к ИИ

После создания чата попробуйте:

**Простой анализ:**
```
Покажи мне основную статистику по данным
```

**С визуализацией:**
```
Создай гистограмму распределения зарплат
```

**Сложный анализ:**
```
Найди корреляцию между возрастом и зарплатой, создай scatter plot
```

**Группировка:**
```
Покажи среднюю зарплату по городам и создай bar chart
```

---

## 🔧 Полезные команды

```bash
# Остановить все
docker-compose down

# Посмотреть логи
docker-compose logs -f

# Перезапустить backend
docker-compose restart backend

# Зайти в контейнер
docker-compose exec backend bash

# Очистить всё и начать заново
docker-compose down -v
docker-compose up -d
docker-compose exec backend python init_db.py
```

---

## ❓ Проблемы?

### Контейнеры не запускаются

```bash
# Проверьте логи
docker-compose logs

# Убедитесь, что порты 5432, 6379, 8000 не заняты
sudo lsof -i :5432
sudo lsof -i :6379
sudo lsof -i :8000
```

### Ошибка подключения к OpenRouter

1. Проверьте API ключ в `backend/.env`
2. Убедитесь, что у вас есть баланс на OpenRouter
3. Проверьте логи: `docker-compose logs backend`

### База данных не инициализируется

```bash
# Пересоздайте базу данных
docker-compose down -v
docker-compose up -d
sleep 10
docker-compose exec backend python init_db.py
```

---

## 📚 Дополнительная информация

- **README.md** - Полная документация
- **docs/CONFIGURATION.md** - Настройка параметров
- **deployment/DIGITAL_OCEAN_DEPLOYMENT.md** - Деплой на сервер
- **docs/LOVABLE_PROMPT.md** - Создание frontend

---

**Счастливого анализа данных! 🎊**

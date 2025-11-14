# Конфигурация Julius AI CSV Agent

## Основные параметры

Все параметры настраиваются через файл `.env` в директории `backend/`.

### История чата (MAX_CHAT_HISTORY)

**Описание:** Количество предыдущих сообщений, которые ИИ-агент помнит в контексте разговора.

**Значение по умолчанию:** `10`

**Рекомендации:**
- **5-10:** Для коротких анализов, экономия токенов
- **10-20:** Оптимально для большинства случаев
- **20-30:** Для сложных анализов с длинной историей

**Как изменить:**
```bash
MAX_CHAT_HISTORY=15
```

**Влияние:**
- ✅ Больше значение = лучше контекст, ИИ лучше понимает историю
- ❌ Больше значение = больше токенов, медленнее ответы

---

### Одновременные пользователи (MAX_CONCURRENT_USERS)

**Описание:** Максимальное количество пользователей, работающих одновременно.

**Значение по умолчанию:** `10`

**Рекомендации:**
- **1-5:** Для тестирования или личного использования
- **10-20:** Для малого бизнеса или команды
- **20-50:** Требует более мощного сервера (4GB+ RAM)

**Как изменить:**
```bash
MAX_CONCURRENT_USERS=20
```

**Примечание:** При увеличении этого параметра убедитесь, что у вас достаточно ресурсов сервера.

---

### Timeout выполнения кода (CODE_EXECUTION_TIMEOUT)

**Описание:** Максимальное время выполнения Python кода в секундах.

**Значение по умолчанию:** `30`

**Рекомендации:**
- **15-30 секунд:** Для небольших файлов (< 100k строк)
- **30-60 секунд:** Для средних файлов (100k-1M строк)
- **60-120 секунд:** Для больших файлов (> 1M строк)

**Как изменить:**
```bash
CODE_EXECUTION_TIMEOUT=60
```

**⚠️ Предупреждение:** Слишком большое значение может привести к зависанию при ошибках в коде.

---

### Попытки исправления ошибок (MAX_RETRIES)

**Описание:** Сколько раз ИИ попытается исправить код при ошибке.

**Значение по умолчанию:** `3`

**Рекомендации:**
- **1-2:** Быстрые ответы, меньше токенов
- **3-5:** Баланс между качеством и скоростью
- **5+:** Максимальная вероятность успеха, но медленно

**Как изменить:**
```bash
MAX_RETRIES=5
```

---

### Размер загружаемых файлов (MAX_UPLOAD_SIZE)

**Описание:** Максимальный размер загружаемого CSV файла в байтах.

**Значение по умолчанию:** `104857600` (100 MB)

**Как изменить:**
```bash
# 50 MB
MAX_UPLOAD_SIZE=52428800

# 200 MB
MAX_UPLOAD_SIZE=209715200

# 500 MB
MAX_UPLOAD_SIZE=524288000
```

**⚠️ Примечание:** Большие файлы требуют больше RAM и времени обработки.

---

### Разрешенные форматы файлов (ALLOWED_EXTENSIONS)

**Описание:** Список разрешенных расширений файлов.

**Значение по умолчанию:** `csv,xlsx,xls`

**Как изменить:**
```bash
ALLOWED_EXTENSIONS=csv,xlsx,xls,tsv,txt
```

---

### CORS Origins (CORS_ORIGINS)

**Описание:** Список разрешенных доменов для CORS.

**Значение по умолчанию:** `http://localhost:3000`

**Как изменить:**
```bash
# Для продакшена
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Для разработки (несколько доменов)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourdomain.com
```

---

### OpenRouter API ключ (OPENROUTER_API_KEY)

**Описание:** API ключ для OpenRouter.

**Как получить:**
1. Зарегистрируйтесь на [OpenRouter.ai](https://openrouter.ai/)
2. Пополните баланс
3. Создайте API ключ в разделе Keys

**Как изменить:**
```bash
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### Модель Claude (CLAUDE_MODEL)

**Описание:** Какую модель Claude использовать через OpenRouter.

**Значение по умолчанию:** `anthropic/claude-sonnet-4.5`

**Доступные модели:**
- `anthropic/claude-sonnet-4.5` - Рекомендуется (баланс цена/качество)
- `anthropic/claude-opus-4` - Максимальное качество (дороже)
- `anthropic/claude-haiku-4` - Быстро и дешево (меньше качество)

**Как изменить:**
```bash
CLAUDE_MODEL=anthropic/claude-opus-4
```

---

### Secret Key (SECRET_KEY)

**Описание:** Секретный ключ для JWT токенов.

**Как сгенерировать:**
```bash
openssl rand -hex 32
```

**Как изменить:**
```bash
SECRET_KEY=ваш_сгенерированный_ключ_64_символа
```

**⚠️ Важно:** Никогда не публикуйте этот ключ! Храните в секрете.

---

### Время жизни токена (ACCESS_TOKEN_EXPIRE_MINUTES)

**Описание:** Сколько минут действителен JWT токен.

**Значение по умолчанию:** `10080` (7 дней)

**Рекомендации:**
- **30-60 минут:** Максимальная безопасность
- **1440 минут (1 день):** Баланс
- **10080 минут (7 дней):** Удобство для пользователей

**Как изменить:**
```bash
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

---

## Конфигурация базы данных

### PostgreSQL (DATABASE_URL)

**Формат:**
```bash
DATABASE_URL=postgresql://username:password@host:port/database
```

**Примеры:**
```bash
# Локальная база данных
DATABASE_URL=postgresql://julius_user:mypassword@localhost:5432/julius_db

# Docker
DATABASE_URL=postgresql://julius_user:mypassword@postgres:5432/julius_db

# Внешний сервер
DATABASE_URL=postgresql://julius_user:mypassword@db.example.com:5432/julius_db
```

---

### Redis (REDIS_URL)

**Формат:**
```bash
REDIS_URL=redis://host:port/database
```

**Примеры:**
```bash
# Локальный Redis
REDIS_URL=redis://localhost:6379/0

# Docker
REDIS_URL=redis://redis:6379/0

# С паролем
REDIS_URL=redis://:password@localhost:6379/0
```

---

## Конфигурация для разных окружений

### Разработка (Development)

```bash
ENVIRONMENT=development
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
MAX_CHAT_HISTORY=10
CODE_EXECUTION_TIMEOUT=30
```

### Продакшен (Production)

```bash
ENVIRONMENT=production
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://yourdomain.com
MAX_CHAT_HISTORY=15
CODE_EXECUTION_TIMEOUT=60
API_WORKERS=4
```

---

## Применение изменений

После изменения параметров в `.env`:

### С Docker:
```bash
docker-compose restart backend
```

### Без Docker:
```bash
# Перезапустите uvicorn
# Ctrl+C и снова:
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## Мониторинг производительности

### Как узнать, нужно ли изменить параметры?

**MAX_CHAT_HISTORY слишком мало:**
- ИИ забывает контекст предыдущих сообщений
- Пользователям приходится повторяться

**MAX_CHAT_HISTORY слишком много:**
- Медленные ответы (> 10 секунд)
- Высокие расходы на API

**CODE_EXECUTION_TIMEOUT слишком мало:**
- Частые timeout ошибки
- Код не успевает выполниться

**CODE_EXECUTION_TIMEOUT слишком много:**
- Зависания при бесконечных циклах в коде

**MAX_RETRIES слишком мало:**
- Много ошибок выполнения кода
- ИИ не успевает исправить проблемы

**MAX_RETRIES слишком много:**
- Очень медленные ответы
- Высокие расходы на API

---

## Рекомендуемые конфигурации

### Для малой команды (5-10 пользователей)

```bash
MAX_CHAT_HISTORY=10
MAX_CONCURRENT_USERS=10
CODE_EXECUTION_TIMEOUT=30
MAX_RETRIES=3
MAX_UPLOAD_SIZE=104857600  # 100MB
```

### Для компании (20-50 пользователей)

```bash
MAX_CHAT_HISTORY=15
MAX_CONCURRENT_USERS=30
CODE_EXECUTION_TIMEOUT=60
MAX_RETRIES=3
MAX_UPLOAD_SIZE=209715200  # 200MB
API_WORKERS=8
```

**Требования к серверу:**
- RAM: 8GB+
- CPU: 4+ cores
- Disk: 50GB+ SSD

---

## Troubleshooting

### Высокие расходы на OpenRouter

1. Уменьшите `MAX_CHAT_HISTORY` до 5-7
2. Уменьшите `MAX_RETRIES` до 2
3. Рассмотрите использование `claude-haiku-4` вместо `claude-sonnet-4.5`

### Медленные ответы

1. Проверьте логи: `docker-compose logs -f backend`
2. Уменьшите `MAX_CHAT_HISTORY`
3. Увеличьте `API_WORKERS`
4. Добавьте больше RAM серверу

### Ошибки выполнения кода

1. Увеличьте `CODE_EXECUTION_TIMEOUT`
2. Увеличьте `MAX_RETRIES`
3. Проверьте логи выполнения

---

**Вопросы?** Создайте Issue в репозитории.

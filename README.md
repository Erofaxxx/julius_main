# Julius AI CSV Agent

🚀 Полнофункциональная система анализа CSV файлов с помощью искусственного интеллекта, использующая Claude Sonnet 4.5 через OpenRouter.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/FastAPI-0.104-green.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/Claude-Sonnet%204.5-purple.svg" alt="Claude">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

## 📋 Описание

Julius AI CSV Agent - это мощная система для анализа CSV файлов с помощью ИИ, созданная как альтернатива Julius.ai. Пользователи могут:

- 📊 Загружать CSV файлы и автоматически получать схему данных
- 💬 Общаться с ИИ-агентом на естественном языке
- 🐍 Получать автоматически сгенерированный Python код для анализа
- 📈 Создавать статические и интерактивные визуализации
- 🔄 Автоматическое исправление ошибок в коде (до 3 попыток)
- 🗂️ Работать с несколькими CSV файлами одновременно
- 💾 Сохранять историю чатов и анализов

## ✨ Основные возможности

### ИИ-Агент
- **Claude Sonnet 4.5** через OpenRouter API
- Понимание естественного языка
- Генерация Python кода для анализа данных
- Автоматическое исправление ошибок
- Контекстная память (настраиваемая история)

### Выполнение кода
- Безопасное выполнение Python в изолированной среде
- Поддержка pandas, numpy, matplotlib, seaborn, plotly
- Timeout защита (30 секунд)
- Resource limits

### Визуализации
- **Статические:** matplotlib, seaborn (PNG, SVG)
- **Интерактивные:** plotly (HTML)
- Автоматическое сохранение и отдача клиенту

### Работа с данными
- Автоматическое определение кодировки
- Извлечение метаданных (типы колонок, примеры данных)
- Превью первых 5 строк
- Статистика по столбцам

### Многопользовательская работа
- JWT аутентификация
- Личные кабинеты
- Изолированные данные пользователей
- Поддержка до 10 одновременных пользователей

## 🏗️ Архитектура

```
┌─────────────────┐
│   Frontend      │  React + TypeScript
│   (Lovable)     │  Tailwind CSS
└────────┬────────┘
         │ HTTPS
         ▼
┌─────────────────┐
│   Nginx         │  Reverse Proxy
│   + SSL         │  Load Balancer
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │  REST API
│   Backend       │  Python 3.11
└────┬───────┬────┘
     │       │
     ▼       ▼
┌─────────┐ ┌──────────┐
│PostgreSQL│ │  Redis   │
│ Database │ │  Cache   │
└──────────┘ └──────────┘
```

## 🚀 Быстрый старт

### Требования

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (рекомендуется)

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd julius-ai-csv-agent
```

### 2. Настройка окружения

```bash
cd backend
cp .env.example .env
```

Отредактируйте `.env` файл:

```bash
# Обязательные параметры
OPENROUTER_API_KEY=your_openrouter_api_key_here
SECRET_KEY=generate_with_openssl_rand_hex_32
DATABASE_URL=postgresql://julius_user:password@localhost:5432/julius_db

# Опциональные параметры
MAX_CHAT_HISTORY=10  # Количество сообщений в контексте
MAX_CONCURRENT_USERS=10
CODE_EXECUTION_TIMEOUT=30
```

### 3. Запуск с Docker Compose (рекомендуется)

```bash
# Создайте .env файл в корне проекта
cat > .env << EOF
DB_PASSWORD=your_strong_password
OPENROUTER_API_KEY=your_openrouter_api_key
SECRET_KEY=your_secret_key
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
EOF

# Запустите все сервисы
docker-compose up -d

# Инициализируйте базу данных
docker-compose exec backend python init_db.py

# Проверьте статус
docker-compose ps

# Проверьте логи
docker-compose logs -f
```

API будет доступен на `http://localhost:8000`

### 4. Запуск без Docker

#### Установите PostgreSQL и Redis

```bash
# Ubuntu/Debian
sudo apt install postgresql-15 redis-server

# macOS
brew install postgresql@15 redis
```

#### Создайте базу данных

```bash
sudo -u postgres psql
CREATE DATABASE julius_db;
CREATE USER julius_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE julius_db TO julius_user;
\q
```

#### Установите Python зависимости

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Инициализируйте базу данных

```bash
python init_db.py
```

#### Запустите сервер

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 📚 Документация API

### Swagger UI
После запуска сервера откройте: `http://localhost:8000/docs`

### Основные endpoints

#### Аутентификация
```http
POST /api/auth/register
POST /api/auth/login
GET /api/auth/me
```

#### Файлы
```http
POST /api/files/upload
GET /api/files/
GET /api/files/{file_id}
DELETE /api/files/{file_id}
```

#### Чаты
```http
POST /api/chats/
GET /api/chats/
GET /api/chats/{chat_id}/messages
POST /api/chats/analyze
DELETE /api/chats/{chat_id}
```

#### Визуализации
```http
GET /api/visualizations/{filename}
```

## 🎨 Frontend

Подробный промпт для создания frontend с помощью Lovable находится в файле:
```
docs/LOVABLE_PROMPT.md
```

Этот файл содержит:
- Полное описание всех компонентов UI
- Примеры кода
- Требования к дизайну
- Интеграцию с API
- Готовый промпт для Lovable

## 🌐 Деплой на Digital Ocean

Полная инструкция по развертыванию на Digital Ocean Ubuntu сервере:
```
deployment/DIGITAL_OCEAN_DEPLOYMENT.md
```

Включает:
- Настройку сервера
- Установку Docker
- Настройку Nginx
- SSL сертификаты
- Мониторинг и логи
- Резервное копирование

## 🔧 Конфигурация

### Настраиваемые параметры

| Параметр | Описание | По умолчанию |
|----------|----------|--------------|
| `MAX_CHAT_HISTORY` | Количество сообщений в контексте | 10 |
| `MAX_CONCURRENT_USERS` | Максимум одновременных пользователей | 10 |
| `CODE_EXECUTION_TIMEOUT` | Timeout выполнения кода (сек) | 30 |
| `MAX_RETRIES` | Попытки исправления ошибок | 3 |
| `MAX_UPLOAD_SIZE` | Максимальный размер файла (байт) | 104857600 (100MB) |

Измените эти параметры в файле `.env`.

## 📊 Примеры использования

### Пример 1: Анализ продаж

**Пользователь загружает:** `sales_data.csv`

**Пользователь пишет:** "Покажи топ-5 продуктов по продажам и создай график"

**ИИ агент:**
1. Анализирует схему данных
2. Генерирует Python код
3. Выполняет код
4. Возвращает результат и график

### Пример 2: Мультифайловый анализ

**Пользователь загружает:** `customers.csv`, `orders.csv`

**Пользователь пишет:** "Соедини данные о клиентах и заказах, покажи средний чек по регионам"

**ИИ агент:**
1. Загружает оба файла как df_0 и df_1
2. Делает JOIN
3. Вычисляет статистику
4. Создает визуализацию

## 🐛 Устранение неполадок

### Backend не запускается

```bash
# Проверьте логи
docker-compose logs backend

# Проверьте подключение к БД
docker-compose exec postgres psql -U julius_user -d julius_db
```

### Ошибки выполнения кода

```bash
# Проверьте права на директории
ls -la backend/uploads backend/outputs

# Пересоздайте контейнер
docker-compose restart backend
```

### API не отвечает

```bash
# Проверьте health endpoint
curl http://localhost:8000/health

# Проверьте статус контейнеров
docker-compose ps
```

## 📝 Логирование

### Просмотр логов

```bash
# Все логи
docker-compose logs -f

# Только backend
docker-compose logs -f backend

# Последние 100 строк
docker-compose logs --tail=100 backend
```

## 🔒 Безопасность

- Все пароли хэшируются с bcrypt
- JWT токены для аутентификации
- CORS защита
- Rate limiting (можно добавить через middleware)
- Code execution в изолированной среде с resource limits
- Валидация входных данных с Pydantic

## 🤝 Контрибьюция

Пулл реквесты приветствуются!

1. Fork проект
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📄 Лицензия

MIT License - смотрите файл LICENSE

## 🙏 Благодарности

- [Claude AI](https://www.anthropic.com/) - ИИ модель
- [OpenRouter](https://openrouter.ai/) - API провайдер
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [Julius.ai](https://julius.ai/) - Вдохновение

## 📧 Контакты

Если у вас есть вопросы или предложения, создайте Issue в репозитории.

---

**Создано с ❤️ для анализа данных с помощью ИИ**

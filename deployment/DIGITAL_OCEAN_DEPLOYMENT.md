# Julius AI CSV Agent - Digital Ocean Deployment Guide

Полное руководство по развертыванию Julius AI CSV Agent на сервере Digital Ocean Ubuntu.

## Оглавление

1. [Создание Droplet](#создание-droplet)
2. [Начальная настройка сервера](#начальная-настройка-сервера)
3. [Установка необходимого ПО](#установка-необходимого-по)
4. [Развертывание приложения](#развертывание-приложения)
5. [Настройка Nginx](#настройка-nginx)
6. [SSL сертификаты](#ssl-сертификаты)
7. [Настройка автозапуска](#настройка-автозапуска)
8. [Мониторинг и логи](#мониторинг-и-логи)

---

## Создание Droplet

1. **Войдите в Digital Ocean** и создайте новый Droplet

2. **Выберите конфигурацию:**
   - **Distribution:** Ubuntu 22.04 LTS
   - **Plan:** Basic (минимум 2GB RAM, 2 vCPUs для 10 пользователей)
   - **Datacenter:** Выберите ближайший к вашим пользователям
   - **Authentication:** SSH ключи (рекомендуется)

3. **Получите IP адрес** вашего Droplet

---

## Начальная настройка сервера

### 1. Подключитесь к серверу

```bash
ssh root@YOUR_SERVER_IP
```

### 2. Обновите систему

```bash
apt update && apt upgrade -y
```

### 3. Создайте нового пользователя (рекомендуется)

```bash
adduser julius
usermod -aG sudo julius
```

### 4. Настройте firewall

```bash
# Разрешите SSH, HTTP и HTTPS
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
```

---

## Установка необходимого ПО

### 1. Установите Docker

```bash
# Установите зависимости
apt install -y apt-transport-https ca-certificates curl software-properties-common

# Добавьте репозиторий Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установите Docker
apt update
apt install -y docker-ce docker-ce-cli containerd.io

# Добавьте пользователя в группу docker
usermod -aG docker julius
```

### 2. Установите Docker Compose

```bash
# Скачайте Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Дайте права на выполнение
chmod +x /usr/local/bin/docker-compose

# Проверьте установку
docker-compose --version
```

### 3. Установите Git

```bash
apt install -y git
```

### 4. Установите Nginx

```bash
apt install -y nginx
```

---

## Развертывание приложения

### 1. Переключитесь на пользователя julius

```bash
su - julius
```

### 2. Клонируйте репозиторий

```bash
cd ~
git clone <ваш_репозиторий_url> julius-ai-csv-agent
cd julius-ai-csv-agent
```

### 3. Создайте файл окружения

```bash
cd backend
cp .env.example .env
nano .env
```

**Заполните следующие переменные:**

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# OpenRouter Configuration
OPENROUTER_API_KEY=your_actual_openrouter_api_key
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# Claude Model
CLAUDE_MODEL=anthropic/claude-sonnet-4.5

# Database Configuration
DATABASE_URL=postgresql://julius_user:your_strong_password@postgres:5432/julius_db

# Redis Configuration
REDIS_URL=redis://redis:6379/0

# JWT Secret (generate with: openssl rand -hex 32)
SECRET_KEY=your_generated_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# File Upload Settings
MAX_UPLOAD_SIZE=104857600
ALLOWED_EXTENSIONS=csv,xlsx,xls
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs

# Chat Settings
MAX_CHAT_HISTORY=10
MAX_CONCURRENT_USERS=10

# Code Execution Settings
CODE_EXECUTION_TIMEOUT=30
MAX_RETRIES=3

# CORS Settings (замените на ваш домен)
CORS_ORIGINS=https://yourdomain.com,http://localhost:3000

# Environment
ENVIRONMENT=production
```

### 4. Создайте .env файл для Docker Compose

```bash
cd ..
nano .env
```

```bash
DB_PASSWORD=your_strong_database_password
OPENROUTER_API_KEY=your_actual_openrouter_api_key
SECRET_KEY=your_generated_secret_key_here
CORS_ORIGINS=https://yourdomain.com
```

### 5. Запустите приложение

```bash
docker-compose up -d
```

### 6. Проверьте статус контейнеров

```bash
docker-compose ps
```

Все контейнеры должны быть в статусе "Up".

### 7. Инициализируйте базу данных

```bash
docker-compose exec backend python init_db.py
```

### 8. Проверьте работу API

```bash
curl http://localhost:8000/health
```

Должен вернуться ответ: `{"status":"healthy"}`

---

## Настройка Nginx

### 1. Создайте конфигурацию Nginx

```bash
sudo nano /etc/nginx/sites-available/julius-ai
```

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    client_max_body_size 100M;

    # API endpoints
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts for long-running requests
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }

    # Visualizations
    location /outputs/ {
        proxy_pass http://localhost:8000/outputs/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Health check
    location /health {
        proxy_pass http://localhost:8000/health;
        proxy_set_header Host $host;
    }

    # Frontend (если размещен на том же сервере)
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 2. Активируйте конфигурацию

```bash
sudo ln -s /etc/nginx/sites-available/julius-ai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## SSL сертификаты

### 1. Установите Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
```

### 2. Получите SSL сертификат

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Следуйте инструкциям. Certbot автоматически настроит Nginx для HTTPS.

### 3. Настройте автообновление сертификата

```bash
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

---

## Настройка автозапуска

Docker Compose уже настроен на автозапуск контейнеров при перезагрузке сервера благодаря `restart: unless-stopped` в docker-compose.yml.

Проверьте автозапуск Docker:

```bash
sudo systemctl enable docker
```

---

## Мониторинг и логи

### Просмотр логов приложения

```bash
# Все логи
docker-compose logs -f

# Логи backend
docker-compose logs -f backend

# Логи базы данных
docker-compose logs -f postgres

# Логи Redis
docker-compose logs -f redis
```

### Мониторинг ресурсов

```bash
# Использование ресурсов контейнерами
docker stats

# Место на диске
df -h

# Память
free -h
```

### Очистка старых файлов

Добавьте cron задачу для очистки старых визуализаций:

```bash
crontab -e
```

Добавьте:

```bash
# Очистка старых файлов каждый день в 3 AM
0 3 * * * docker-compose -f /home/julius/julius-ai-csv-agent/docker-compose.yml exec -T backend python -c "from app.services.code_executor import CodeExecutor; CodeExecutor().clean_old_outputs(max_age_hours=24)"
```

---

## Обновление приложения

### 1. Остановите контейнеры

```bash
cd ~/julius-ai-csv-agent
docker-compose down
```

### 2. Получите обновления

```bash
git pull origin main
```

### 3. Пересоберите и запустите

```bash
docker-compose build
docker-compose up -d
```

---

## Резервное копирование

### Создание бэкапа базы данных

```bash
# Создайте директорию для бэкапов
mkdir -p ~/backups

# Создайте бэкап
docker-compose exec -T postgres pg_dump -U julius_user julius_db > ~/backups/julius_db_$(date +%Y%m%d_%H%M%S).sql
```

### Автоматическое резервное копирование

Добавьте в crontab:

```bash
# Бэкап каждый день в 2 AM
0 2 * * * cd /home/julius/julius-ai-csv-agent && docker-compose exec -T postgres pg_dump -U julius_user julius_db > /home/julius/backups/julius_db_$(date +\%Y\%m\%d_\%H\%M\%S).sql
```

### Восстановление из бэкапа

```bash
docker-compose exec -T postgres psql -U julius_user julius_db < ~/backups/your_backup_file.sql
```

---

## Безопасность

### 1. Регулярно обновляйте систему

```bash
sudo apt update && sudo apt upgrade -y
```

### 2. Настройте fail2ban

```bash
sudo apt install -y fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### 3. Измените SSH порт (опционально)

```bash
sudo nano /etc/ssh/sshd_config
# Измените Port 22 на другой порт
sudo systemctl restart sshd
sudo ufw allow new_port/tcp
```

---

## Устранение неполадок

### Контейнеры не запускаются

```bash
# Проверьте логи
docker-compose logs

# Пересоздайте контейнеры
docker-compose down -v
docker-compose up -d
```

### Ошибки подключения к базе данных

```bash
# Проверьте, что PostgreSQL запущен
docker-compose ps postgres

# Проверьте подключение
docker-compose exec postgres psql -U julius_user -d julius_db
```

### Проблемы с выполнением кода

```bash
# Проверьте логи backend
docker-compose logs -f backend

# Проверьте права на директории
ls -la backend/uploads backend/outputs
```

---

## Полезные команды

```bash
# Перезапустить все сервисы
docker-compose restart

# Перезапустить только backend
docker-compose restart backend

# Посмотреть использование ресурсов
docker stats

# Войти в контейнер backend
docker-compose exec backend bash

# Войти в PostgreSQL
docker-compose exec postgres psql -U julius_user -d julius_db

# Очистить Docker кэш
docker system prune -a
```

---

## Поддержка

Если возникли проблемы, проверьте:

1. Логи контейнеров: `docker-compose logs`
2. Логи Nginx: `sudo tail -f /var/log/nginx/error.log`
3. Системные логи: `sudo journalctl -xe`

---

**Поздравляем! Ваш Julius AI CSV Agent успешно развернут на Digital Ocean!**

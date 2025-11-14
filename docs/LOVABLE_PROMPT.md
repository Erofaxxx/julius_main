# Промпт для Lovable: Создание Frontend для Julius AI CSV Agent

---

## Описание проекта

Создайте современное веб-приложение для анализа CSV файлов с помощью искусственного интеллекта. Приложение должно быть похоже на Julius.ai и предоставлять пользователям возможность загружать CSV файлы, общаться с ИИ-агентом для анализа данных и получать визуализации.

---

## Технический стек

- **Frontend Framework:** React с TypeScript
- **Styling:** Tailwind CSS
- **UI Components:** shadcn/ui или Radix UI
- **State Management:** React Context API или Zustand
- **HTTP Client:** Axios
- **Charts:** Recharts или Chart.js для статических графиков
- **Code Highlighting:** Prism.js или Monaco Editor
- **File Upload:** React Dropzone
- **Authentication:** JWT tokens (хранить в localStorage)

---

## Backend API

Приложение подключается к готовому backend API со следующими endpoints:

**Base URL:** `https://api.yourdomain.com` или `http://localhost:8000` для разработки

### Authentication Endpoints

```
POST /api/auth/register
Body: { "email": "user@example.com", "username": "username", "password": "password" }
Response: { "id": 1, "email": "user@example.com", "username": "username", ... }

POST /api/auth/login
Body: { "email": "user@example.com", "password": "password" }
Response: { "access_token": "...", "token_type": "bearer" }

GET /api/auth/me
Headers: { "Authorization": "Bearer <token>" }
Response: { "id": 1, "email": "user@example.com", "username": "username", ... }
```

### File Endpoints

```
POST /api/files/upload
Headers: { "Authorization": "Bearer <token>" }
Body: FormData with file
Response: { "id": 1, "filename": "...", "original_filename": "data.csv", "columns": [...], "preview_data": [...], ... }

GET /api/files/
Headers: { "Authorization": "Bearer <token>" }
Response: [{ "id": 1, "filename": "...", ... }, ...]

GET /api/files/{file_id}
Headers: { "Authorization": "Bearer <token>" }
Response: { "id": 1, ... }

DELETE /api/files/{file_id}
Headers: { "Authorization": "Bearer <token>" }
Response: { "message": "File deleted successfully" }
```

### Chat Endpoints

```
POST /api/chats/
Headers: { "Authorization": "Bearer <token>" }
Body: { "csv_file_id": 1, "title": "Analysis of sales data" }
Response: { "id": 1, "csv_file_id": 1, "title": "...", ... }

GET /api/chats/
Headers: { "Authorization": "Bearer <token>" }
Response: [{ "id": 1, ... }, ...]

GET /api/chats/{chat_id}/messages
Headers: { "Authorization": "Bearer <token>" }
Response: [{ "id": 1, "role": "user", "content": "...", ... }, ...]

POST /api/chats/analyze
Headers: { "Authorization": "Bearer <token>" }
Body: { "chat_id": 1, "message": "Show me sales trends", "csv_file_ids": [1, 2] }
Response: { "message_id": 1, "analysis": "...", "code": "...", "visualizations": [...], ... }

DELETE /api/chats/{chat_id}
Headers: { "Authorization": "Bearer <token>" }
```

### Visualization Endpoints

```
GET /api/visualizations/{filename}
Headers: { "Authorization": "Bearer <token>" }
Returns the visualization file (PNG, SVG, or HTML)
```

---

## Основные страницы и компоненты

### 1. **Landing Page (для неавторизованных пользователей)**

**Элементы:**
- Заголовок с названием приложения и слоганом
- Краткое описание возможностей
- Кнопки "Sign Up" и "Login"
- Примеры анализа (скриншоты или демо)
- Список ключевых функций

**Дизайн:**
- Современный, чистый дизайн
- Градиентный фон или анимация
- Адаптивная верстка

---

### 2. **Страница регистрации (/register)**

**Элементы:**
- Форма с полями:
  - Email (с валидацией)
  - Username
  - Password (с индикатором силы пароля)
  - Confirm Password
- Кнопка "Sign Up"
- Ссылка "Already have an account? Login"
- Обработка ошибок (показывать сообщения об ошибках)

**Логика:**
- POST на `/api/auth/register`
- При успехе - автоматический вход и редирект на дашборд
- При ошибке - показать сообщение

---

### 3. **Страница входа (/login)**

**Элементы:**
- Форма с полями:
  - Email
  - Password
- Кнопка "Login"
- Ссылка "Don't have an account? Sign Up"
- Опция "Remember me" (опционально)

**Логика:**
- POST на `/api/auth/login`
- Сохранить токен в localStorage
- Редирект на дашборд

---

### 4. **Главная страница / Дашборд (/dashboard)**

**Верхняя панель (Header):**
- Логотип приложения
- Имя пользователя
- Кнопка "Upload CSV"
- Кнопка "Logout"

**Боковая панель (Sidebar):**
- Список загруженных CSV файлов
  - Название файла
  - Размер
  - Дата загрузки
  - Кнопка удаления
  - При клике на файл - показать его чаты
- Кнопка "Upload New File"

**Главная область:**

**Если файлов нет:**
- Пустое состояние с иконкой
- Текст: "Upload your first CSV file to get started"
- Кнопка "Upload CSV"

**Если файл выбран:**
- Показать информацию о файле:
  - Название
  - Количество строк и столбцов
  - Превью данных (первые 5 строк в таблице)
  - Информация о столбцах (название, тип, количество уникальных значений)
- Список чатов для этого файла
- Кнопка "Start New Analysis"

---

### 5. **Страница чата / Анализа (/chat/{chat_id})**

Это главная страница для взаимодействия с ИИ-агентом.

**Макет:**

```
┌─────────────────────────────────────────────────────┐
│ Header: File name | Back to Dashboard | Settings    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Chat Messages Area (scrollable)                    │
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │ User Message:                                  │ │
│  │ "Show me sales trends by region"              │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │ Assistant Response:                            │ │
│  │                                                │ │
│  │ [Analysis Text]                                │ │
│  │ I'll analyze the sales data by region...      │ │
│  │                                                │ │
│  │ [Collapsible Code Block] ▼                     │ │
│  │ ```python                                      │ │
│  │ import pandas as pd                            │ │
│  │ ...                                            │ │
│  │ ```                                            │ │
│  │                                                │ │
│  │ [Execution Results]                            │ │
│  │ Total sales: $1,234,567                        │ │
│  │                                                │ │
│  │ [Visualizations]                               │ │
│  │ 📊 Sales by Region Chart                       │ │
│  │ [Chart Image or Interactive Plotly]            │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
├─────────────────────────────────────────────────────┤
│ Input Area:                                         │
│ ┌─────────────────────────────────────────────────┐ │
│ │ Type your question...                    [Send]│ │
│ └─────────────────────────────────────────────────┘ │
│ 📎 Attach additional CSV files (optional)          │
└─────────────────────────────────────────────────────┘
```

**Компоненты сообщений:**

**User Message Component:**
- Аватар пользователя
- Текст сообщения
- Время отправки

**Assistant Message Component:**
- Иконка AI
- Анализ (текстовое описание)
- Код (collapsible, с подсветкой синтаксиса)
  - Кнопка "Show Code" / "Hide Code"
  - Кнопка "Copy Code"
- Результаты выполнения (stdout)
  - В отдельном блоке с моноширинным шрифтом
- Визуализации
  - Для PNG/SVG: показать изображение
  - Для HTML: встроить iframe или показать в модальном окне
  - Кнопка "Download" для каждой визуализации
- Ошибки (если есть)
  - Красный блок с текстом ошибки
  - Если была retry попытка - показать количество попыток
- Время ответа

**Input Area:**
- Textarea для ввода вопроса
- Кнопка "Send" (или Enter для отправки)
- Индикатор загрузки во время обработки запроса
- Опция прикрепить дополнительные CSV файлы для мультифайлового анализа
- Показывать "AI is typing..." во время генерации ответа

**Логика:**
- Загрузить историю сообщений при открытии: `GET /api/chats/{chat_id}/messages`
- Отправить новое сообщение: `POST /api/chats/analyze`
- Показать loading state во время запроса
- Обновить чат с новым сообщением
- Автоскролл к последнему сообщению
- Обработать визуализации - загрузить изображения через `/api/visualizations/{filename}`

---

### 6. **Компонент загрузки файла (Upload Modal)**

**Элементы:**
- Drag & Drop область для файла
- Или кнопка "Browse Files"
- Показать название файла после выбора
- Progress bar во время загрузки
- Показать превью данных после успешной загрузки
- Кнопка "Start Analyzing" - создает новый чат

**Логика:**
- Валидация файла (размер, формат)
- POST на `/api/files/upload` с FormData
- Показать progress
- После успешной загрузки - показать превью
- Опция сразу начать анализ или вернуться к списку файлов

---

## Детальные требования к UI/UX

### Стилистика

**Цветовая схема:**
- Основной цвет: Синий (#3B82F6) или фиолетовый (#8B5CF6)
- Акцентный цвет: Изумрудный (#10B981)
- Фон: Светло-серый (#F9FAFB) для light mode
- Темная тема: опционально, но приветствуется

**Типографика:**
- Заголовки: Inter или Poppins (bold)
- Основной текст: Inter или System UI
- Код: JetBrains Mono или Fira Code

**Компоненты:**
- Закругленные углы (rounded-lg)
- Тени для карточек
- Плавные переходы и анимации
- Иконки: Lucide Icons или Heroicons

### Адаптивность

- Мобильная версия (< 768px):
  - Боковая панель превращается в drawer/modal
  - Стэк вертикальной компоновки
  - Адаптивные таблицы (горизонтальная прокрутка)

- Планшет (768px - 1024px):
  - Компактная боковая панель
  - Двухколоночный layout

- Десктоп (> 1024px):
  - Полная боковая панель
  - Широкая область чата

### UX детали

**Loading States:**
- Скелетоны для загрузки данных
- Spinner для отправки запросов
- "AI is typing..." во время генерации ответа

**Error Handling:**
- Toast notifications для ошибок
- Inline errors в формах
- Retry кнопки при неудачах

**Empty States:**
- Красивые иллюстрации
- Понятные инструкции
- Call-to-action кнопки

**Confirmations:**
- Модальное окно при удалении файлов/чатов
- "Are you sure?" диалоги

**Feedback:**
- Success toast при успешных действиях
- Плавные анимации переходов
- Индикаторы прогресса

---

## Дополнительные функции

### 1. **Multi-file Analysis**

В чате пользователь может выбрать несколько CSV файлов для совместного анализа:
- Checkbox или dropdown для выбора дополнительных файлов
- ИИ получит доступ ко всем выбранным файлам
- Показать список активных файлов в шапке чата

### 2. **Code Execution Visibility**

- Показывать количество retry попыток
- Если код был исправлен - показать diff (опционально)
- Время выполнения кода

### 3. **Export Options**

- Экспорт чата в PDF или Markdown
- Скачивание всех визуализаций одним архивом
- Экспорт результатов анализа

### 4. **Search & Filter**

- Поиск по чатам
- Фильтрация файлов по дате, размеру
- Сортировка

### 5. **Settings Page**

- Изменение MAX_CHAT_HISTORY (сколько сообщений помнить)
- Настройки темы
- Управление аккаунтом

---

## Состояния приложения

### Global State (Context или Zustand)

```typescript
interface AppState {
  user: User | null;
  token: string | null;
  files: CSVFile[];
  chats: Chat[];
  currentChat: Chat | null;
  messages: Message[];
  isLoading: boolean;
  error: string | null;
}
```

### Actions

```typescript
- login(email, password)
- register(email, username, password)
- logout()
- uploadFile(file)
- deleteFile(fileId)
- createChat(csvFileId, title?)
- deleteChat(chatId)
- sendMessage(chatId, message, csvFileIds?)
- loadMessages(chatId)
- loadFiles()
- loadChats()
```

---

## Пример компонента сообщения

```tsx
interface MessageProps {
  message: Message;
}

function AssistantMessage({ message }: MessageProps) {
  const [showCode, setShowCode] = useState(false);

  return (
    <div className="flex gap-4 p-4 bg-white rounded-lg shadow">
      <div className="flex-shrink-0">
        <AIIcon />
      </div>
      <div className="flex-1">
        {/* Analysis */}
        <div className="prose mb-4">
          {message.content}
        </div>

        {/* Code */}
        {message.code && (
          <div className="mb-4">
            <button
              onClick={() => setShowCode(!showCode)}
              className="text-blue-600 font-medium"
            >
              {showCode ? 'Hide' : 'Show'} Code
            </button>
            {showCode && (
              <CodeBlock code={message.code} language="python" />
            )}
          </div>
        )}

        {/* Execution Results */}
        {message.execution_result && (
          <div className="bg-gray-50 p-4 rounded font-mono text-sm mb-4">
            <pre>{message.execution_result.output}</pre>
          </div>
        )}

        {/* Visualizations */}
        {message.visualizations?.map((viz, idx) => (
          <Visualization key={idx} viz={viz} />
        ))}

        {/* Error */}
        {message.error && (
          <div className="bg-red-50 border border-red-200 p-4 rounded text-red-700">
            {message.error}
          </div>
        )}

        <div className="text-xs text-gray-500 mt-2">
          {formatTime(message.created_at)}
        </div>
      </div>
    </div>
  );
}
```

---

## API Integration

### Axios Setup

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

---

## Environment Variables

Создайте `.env` файл:

```bash
VITE_API_URL=https://api.yourdomain.com
# or for development:
# VITE_API_URL=http://localhost:8000
```

---

## Deployment

Приложение должно быть готово к деплою на:
- Vercel
- Netlify
- Digital Ocean App Platform

Добавьте build скрипты в package.json.

---

## Финальный чеклист

✅ Аутентификация (регистрация, вход, выход)
✅ Загрузка CSV файлов с drag & drop
✅ Просмотр списка файлов
✅ Создание чатов для файлов
✅ Отправка сообщений и получение анализа от ИИ
✅ Отображение кода с подсветкой синтаксиса
✅ Отображение результатов выполнения
✅ Отображение визуализаций (статических и интерактивных)
✅ Обработка ошибок и retry логики
✅ Мультифайловый анализ
✅ Адаптивный дизайн
✅ Loading states и error handling
✅ Удаление файлов и чатов
✅ Collapsible код блоки
✅ Toast notifications
✅ Empty states

---

**Создайте красивое, интуитивное и функциональное приложение для анализа CSV файлов!**

Используйте современные UI паттерны, плавные анимации и убедитесь, что приложение работает быстро и надежно.

Удачи! 🚀

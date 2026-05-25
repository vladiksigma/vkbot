# VK Music Telegram Bot

Telegram бот, который по ссылке на VK плейлист скачивает и отправляет все треки.

## Возможности

- Парсинг различных форматов ссылок на VK плейлисты
- Скачивание всех треков из плейлиста
- Отправка треков как аудио-файлов в Telegram (с метаданными: исполнитель, название, длительность)
- Прогресс-сообщения в процессе работы

## Установка и запуск

### Требования

- Python 3.11+
- Telegram Bot Token (от [@BotFather](https://t.me/BotFather))
- VK аккаунт (логин/пароль) или VK токен (Kate Mobile / VK Admin)

### Локальный запуск

```bash
# Установить зависимости
pip install .

# Настроить переменные окружения
cp .env.example .env
# Отредактировать .env — добавить токены

# Запустить бота
python -m bot.main
```

### Docker

```bash
docker build -t vk-music-bot .
docker run --env-file .env vk-music-bot
```

### Деплой на Fly.io

```bash
fly launch
fly secrets set TELEGRAM_BOT_TOKEN=... VK_LOGIN=... VK_PASSWORD=...
fly deploy
```

## Переменные окружения

| Переменная | Описание |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Токен бота от @BotFather |
| `VK_LOGIN` | Логин VK (телефон) |
| `VK_PASSWORD` | Пароль VK |
| `VK_TOKEN` | Альтернатива логину — VK токен (Kate Mobile) |

## Формат ссылок

Бот поддерживает следующие форматы:
- `https://vk.com/music/playlist/{owner_id}_{album_id}_{access_hash}`
- `https://vk.com/audio?act=audio_playlist{owner_id}_{album_id}_{access_hash}`

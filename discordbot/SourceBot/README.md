# Source Cheat Discord Bot

Discord бот для магазина Source Cheat с системой тикетов.

## ?? Установка

1. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

2. **Настройте бота:**
   
   Откройте `bot.py` и замените следующие значения:
   ```python
   BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # Токен вашего бота
   ADMIN_ROLE_ID = 123456789  # ID роли администратора
   TICKET_CATEGORY_ID = 123456789  # ID категории для тикетов
   ```

3. **Добавьте аватарку бота:**
   
   Поместите изображение призрака в папку `assets/ghost.png`

4. **Запустите бота:**
```bash
python bot.py
```

## ?? Команды

| Команда | Описание |
|---------|----------|
| `/shop` | Показать магазин с кнопкой покупки |
| `/setup` | Создать постоянное сообщение магазина в канале (только для админов) |

## ?? Настройка Discord бота

1. Перейдите на [Discord Developer Portal](https://discord.com/developers/applications)
2. Создайте новое приложение с именем `sourcecheat`
3. Перейдите в раздел "Bot" и создайте бота
4. Установите аватарку (изображение призрака)
5. Скопируйте токен бота
6. В разделе "OAuth2" ? "URL Generator":
   - Scopes: `bot`, `applications.commands`
   - Bot Permissions: `Manage Channels`, `Send Messages`, `Embed Links`, `Attach Files`, `Read Message History`, `Manage Roles`
7. Пригласите бота на сервер по сгенерированной ссылке

## ?? Цены

- **1 день** — 190? (~$2.5)
- **7 дней** — 490? (~$6.5)
- **30 дней** — 1190? (~$16)
- **Навсегда** — 3790? (~$50)

## ?? Структура проекта

```
SourceCheatBot/
??? bot.py              # Основной файл бота
??? requirements.txt    # Зависимости
??? README.md          # Документация
??? assets/
    ??? ghost.png      # Аватарка призрака
```

## ?? Система тикетов

При нажатии на кнопку с подпиской создается приватный канал:
- Формат имени: `{срок}-{username}` (например: `1d-john`, `LT-mike`)
- Доступ: только пользователь и администраторы
- Администраторы могут закрыть тикет кнопкой

## ?? Ссылки

- Сайт: https://sourcecheat.net/
- Telegram: https://t.me/sourcecheat

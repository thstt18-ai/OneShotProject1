# AI Earning Orchestrator v6.0 - Telegram Full-Control Edition

## Обзор проекта

Полностью автономная система заработка с управлением через Telegram Bot (только кнопки, никаких команд). ML-оптимизация, multi-account rotation, auto-retry с экспоненциальной задержкой, центральный оркестратор с 3 режимами работы.

**Дата обновления:** 2025-11-06  
**Версия:** 6.0 (обновлено с v5.0)  
**Статус:** Production Ready  
**Целевой доход:** 3000-5000₽/день (пассивный доход без участия человека)

## Архитектура

Проект состоит из следующих модулей:

### Core модули
- `core/platform_manager.py` - Управление платформами (TaskPay, Толока, 2Captcha, VKtarget, Kwork)
- `core/task_analyzer.py` - Анализ и приоритизация заданий
- `core/executor.py` - Выполнение заданий (простые, средние, сложные)
- `core/payment_handler.py` - Автоматические выводы средств

### Крипто модули
- `crypto/wallet_manager.py` - USDT TRC20, TON, Bitcoin кошельки
- `crypto/p2p_connector.py` - P2P обмен RUB → USDT
- `crypto/tx_handler.py` - Логирование транзакций

### Telegram интеграция (v6.0 - полностью переработано)
- `telegram/ui_controller.py` - Контроллер кнопочного UI
- `telegram/keyboards.py` - Все клавиатуры и меню
- `telegram/admin_panel.py` - Админ-панель с PIN-аутентификацией
- `telegram/inline_editors.py` - Inline-редактирование настроек
- `telegram/bot_controller.py` - Управление через команды (v5.0, устарело)
- `telegram/notification.py` - Push-уведомления

### AI модули
- `ai/content_generator.py` - Gemini API для генерации контента
- `ai/uniqueness_checker.py` - Проверка уникальности текстов

### Автоматизация
- `automation/browser_controller.py` - Selenium для веб-задач

### Аналитика
- `analytics/income_tracker.py` - ML-оптимизация стратегии

## Конфигурация

Все настройки вынесены в файлы:

- `config/admin.yaml` - **НОВОЕ v6.0** - Админ ID, PIN-код, права доступа
- `config/settings.json` - Общие настройки системы (цель дня, режим работы)
- `config/crypto.yaml` - Криптовалютные адреса и лимиты
- `config/telegram.yaml` - Telegram Bot Token и chat IDs
- `config/platforms.yaml` - Credentials и настройки платформ

## Используемые технологии

- **Python 3.11+**
- **aiogram** - Telegram Bot API
- **google-generativeai** - Gemini AI
- **selenium** - Автоматизация браузера
- **requests** - HTTP клиент
- **PyYAML** - Конфигурационные файлы
- **pandas, numpy, scikit-learn** - ML-аналитика

## Безопасность

- Приватные ключи хранятся в `.env` (зашифровано)
- Поддержка 2FA для Telegram
- Лимиты на вывод: макс 500₽/день с аккаунта
- Использование некастодиальных кошельков
- Логирование всех операций

## Новые возможности v6.0

**2025-11-06:**
- ✅ **100% кнопочное управление Telegram** - убраны все команды `/`, только интуитивные кнопки
- ✅ **Админ-панель с PIN-аутентификацией** - защита от несанкционированного доступа
- ✅ **Центральный оркестратор** - координация всех модулей (core/orchestrator.py)
- ✅ **3 режима работы** - Intelligent, Schedule, Emergency
- ✅ **ML-оптимизатор** - автоматическая оптимизация стратегии (ml/optimizer.py)
- ✅ **Income Predictor** - прогнозирование дохода на основе истории (ml/predictor.py)
- ✅ **Multi-Account Rotation** - автоматическая ротация между 3 аккаунтами (core/account_rotator.py)
- ✅ **Auto-Retry с backoff** - экспоненциальная задержка при повторах (utils/decorators.py)
- ✅ **Inline-редактирование** - изменение настроек без ввода команд (telegram/inline_editors.py)
- ✅ **Smart Pause** - автоматическая пауза при низкой производительности
- ✅ **Кнопочные клавиатуры** - структурированное меню с подменю (telegram/keyboards.py)
- ✅ **Полная документация v6.0** - V6_FEATURES.md с подробным руководством

## Возможности v5.0 (сохранены)

- ✅ ML-оптимизация с Random Forest (analytics/ml_optimizer.py)
- ✅ Content Recycling System (ai/content_recycler.py)
- ✅ Anti-Ban Manager с профилями (automation/antiban_manager.py)
- ✅ Proxy Manager для IP-ротации (automation/proxy_manager.py)
- ✅ Dynamic Pricing Engine в task_analyzer
- ✅ Answer Database - 500+ шаблонов (core/answer_database.py)

## Известные ограничения

- Для реальных криптовалютных операций требуется установка `tronpy` / `tonpy`
- ChromeDriver должен быть установлен для полной работы Selenium
- API ключи должны быть настроены в `.env`
- Агент работает в режиме симуляции без реальных credentials

## Как запустить v6.0

1. **Настройте `.env`:**
```env
TELEGRAM_BOT_TOKEN=your_token
GEMINI_API_KEY=your_key
```

2. **Настройте `config/admin.yaml`:**
```yaml
admin:
  admin_id: YOUR_TELEGRAM_ID  # Узнать в @userinfobot
  pin_code: "1234"
```

3. **Запустите систему:**
```bash
python main_v6.py
```

4. **Управляйте через Telegram:**
- Откройте бота
- Используйте кнопочное меню
- Для админ-панели введите PIN-код

## Файлы запуска

- `main_v6.py` - **Новая версия 6.0** с оркестратором
- `main.py` - Версия 5.0 (для совместимости)
- `demo.py` - Демонстрационный режим

## Документация

- `V6_FEATURES.md` - Полная документация v6.0
- `V5_FEATURES.md` - Документация v5.0
- `README.md` - Общее описание проекта

## Планы развития v7.0

- Веб-дашборд с графиками в реальном времени
- Автоматическая регистрация новых аккаунтов
- Поддержка ETH, BNB кошельков
- VPN-ротация
- Голосовое управление через Telegram

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

class TelegramKeyboards:
    """Все клавиатуры для Telegram Bot v6.0 - только кнопки, никаких команд"""
    
    @staticmethod
    def main_menu():
        """Главное меню"""
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add(
            KeyboardButton("💰 Текущий доход"),
            KeyboardButton("📊 Статистика")
        )
        keyboard.add(
            KeyboardButton("⚙️ Настройки"),
            KeyboardButton("🚨 Админ-панель")
        )
        return keyboard
    
    @staticmethod
    def income_menu():
        """Подменю 'Текущий доход'"""
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add(
            KeyboardButton("🔄 Обновить балансы"),
            KeyboardButton("💸 Вывести сейчас")
        )
        keyboard.add(
            KeyboardButton("📜 История выводов"),
            KeyboardButton("◀️ Назад")
        )
        return keyboard
    
    @staticmethod
    def stats_menu():
        """Подменю 'Статистика'"""
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add(
            KeyboardButton("📅 За сегодня"),
            KeyboardButton("📆 За неделю")
        )
        keyboard.add(
            KeyboardButton("🔮 ML-прогноз"),
            KeyboardButton("🏆 Топ платформ")
        )
        keyboard.add(KeyboardButton("◀️ Назад"))
        return keyboard
    
    @staticmethod
    def settings_menu():
        """Подменю 'Настройки'"""
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add(
            KeyboardButton("🎯 Цель дня"),
            KeyboardButton("⏰ График работы")
        )
        keyboard.add(
            KeyboardButton("🔐 API ключи"),
            KeyboardButton("📈 Лимиты")
        )
        keyboard.add(KeyboardButton("◀️ Назад"))
        return keyboard
    
    @staticmethod
    def admin_menu():
        """Админ-панель (только для ADMIN_ID)"""
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add(
            KeyboardButton("✅ Start/Stop"),
            KeyboardButton("📈 ML-переобучение")
        )
        keyboard.add(
            KeyboardButton("🆕 Добавить аккаунт"),
            KeyboardButton("🛡️ Проверить баны")
        )
        keyboard.add(
            KeyboardButton("📧 Экспорт логов"),
            KeyboardButton("🔧 Режим работы")
        )
        keyboard.add(KeyboardButton("◀️ Назад"))
        return keyboard
    
    @staticmethod
    def mode_selection():
        """Выбор режима работы"""
        keyboard = InlineKeyboardMarkup()
        keyboard.add(
            InlineKeyboardButton("🧠 Intelligent Mode", callback_data="mode_intelligent"),
            InlineKeyboardButton("📅 Schedule Mode", callback_data="mode_schedule")
        )
        keyboard.add(
            InlineKeyboardButton("🚨 Emergency Mode", callback_data="mode_emergency")
        )
        return keyboard
    
    @staticmethod
    def confirm_action(action: str):
        """Подтверждение критического действия"""
        keyboard = InlineKeyboardMarkup()
        keyboard.add(
            InlineKeyboardButton("✅ Подтвердить", callback_data=f"confirm_{action}"),
            InlineKeyboardButton("❌ Отмена", callback_data="cancel")
        )
        return keyboard
    
    @staticmethod
    def platform_selection():
        """Выбор платформы"""
        keyboard = InlineKeyboardMarkup()
        keyboard.add(
            InlineKeyboardButton("TaskPay", callback_data="platform_taskpay"),
            InlineKeyboardButton("Толока", callback_data="platform_toloka")
        )
        keyboard.add(
            InlineKeyboardButton("2Captcha", callback_data="platform_captcha"),
            InlineKeyboardButton("VKtarget", callback_data="platform_vktarget")
        )
        keyboard.add(
            InlineKeyboardButton("Kwork", callback_data="platform_kwork")
        )
        return keyboard

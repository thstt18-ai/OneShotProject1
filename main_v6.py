#!/usr/bin/env python3
import asyncio
import logging
import signal
import sys
from pathlib import Path

from core.orchestrator import EarningOrchestrator
from telegram.bot_controller import TelegramBotController

Path('logs').mkdir(exist_ok=True)
Path('data').mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/orchestrator_v6.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class EarningSystemV6:
    """Главный класс системы v6.0"""

    def __init__(self):
        logger.info("🚀 Инициализация AI Earning System v6.0...")

        self.orchestrator = EarningOrchestrator()
        self.telegram_bot = TelegramBotController()

        if self.telegram_bot.bot:
            self.telegram_bot.set_dependencies(orchestrator=self.orchestrator)
        else:
            logger.warning("⚠️ Telegram Bot не настроен. Установите TELEGRAM_BOT_TOKEN в Secrets для включения Telegram управления.")
        
        # Запустить Flask API для Mini App
        self.start_web_api()

        logger.info("✅ AI Earning System v6.0 инициализирован")
    
    def start_web_api(self):
        """Запустить Flask API в отдельном потоке"""
        try:
            import threading
            from web.api import init_api, run_api
            
            init_api(self.orchestrator)
            
            # Запуск в daemon потоке
            api_thread = threading.Thread(
                target=run_api, 
                args=(5000,), 
                daemon=True,
                name="FlaskAPI"
            )
            api_thread.start()
            logger.info("🌐 Flask API запущен на порту 5000")
            self.api_thread = api_thread
        except ImportError as e:
            logger.warning(f"⚠️ Flask не установлен: {e}")
            logger.warning("⚠️ Mini App будет недоступно, но система продолжит работу")
            self.api_thread = None
        except Exception as e:
            logger.error(f"❌ Ошибка запуска Flask API: {e}", exc_info=True)
            logger.warning("⚠️ Mini App будет недоступно, но система продолжит работу")
            self.api_thread = None

    def _signal_handler(self, signum, frame):
        """Обработчик сигналов"""
        logger.info("⏹️ Получен сигнал остановки")
        self.running = False
        self.orchestrator.stop_system()

    async def startup(self):
        """Запуск системы"""
        logger.info("🔌 Запуск компонентов...")

        if self.telegram_bot.bot:
            self.telegram_bot.run_bot_async()
            await self.telegram_bot.send_notification(
                "✅ AI Earning System v6.0 запущен\n\n"
                f"🔧 Режим: {self.orchestrator.get_mode()}\n"
                f"🎯 Цель дня: {self.orchestrator.settings.get('daily_target_rub', 3000)}₽\n"
                "📱 Используйте /help для списка команд"
            )

        logger.info("✅ Все компоненты запущены")

    async def main_loop(self):
        """Главный цикл"""
        orchestrator_task = asyncio.create_task(self.orchestrator.run())

        try:
            await orchestrator_task
        except asyncio.CancelledError:
            logger.info("⏹️ Цикл остановлен")

    async def shutdown(self):
        """Остановка системы"""
        logger.info("🛑 Остановка AI Earning System v6.0...")

        if self.telegram_bot.bot:
            await self.telegram_bot.send_notification(
                "🛑 AI Earning System v6.0 остановлен\n\n"
                f"💰 Заработано сегодня: {self.orchestrator.earned_today:.2f}₽"
            )
            await self.telegram_bot.shutdown()

        logger.info("✅ Система остановлена")

    async def run(self):
        """Запуск системы"""
        try:
            await self.startup()
            await self.main_loop()
        except KeyboardInterrupt:
            logger.info("⌨️ Прервано пользователем")
        except Exception as e:
            logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
        finally:
            await self.shutdown()

def check_dependencies():
    """Проверить критические зависимости"""
    missing = []
    
    try:
        import flask
    except ImportError:
        missing.append('flask')
    
    try:
        import flask_cors
    except ImportError:
        missing.append('flask-cors')
    
    try:
        import aiogram
    except ImportError:
        missing.append('aiogram')
    
    if missing:
        logger.warning(f"⚠️ Отсутствуют зависимости: {', '.join(missing)}")
        logger.info("📦 Устанавливаю зависимости...")
        import subprocess
        try:
            result = subprocess.run(['pip', 'install'] + missing, check=True, capture_output=True, text=True)
            logger.info("✅ Зависимости установлены")
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Ошибка установки зависимостей: {e.stderr}")
            logger.warning("⚠️ Некоторые функции могут быть недоступны")

def main():
    """Точка входа"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║     🤖  AI EARNING ORCHESTRATOR v6.0  🤖                 ║
    ║         Telegram Full-Control Edition                     ║
    ║                                                           ║
    ║  Полностью автономная система с кнопочным управлением    ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Проверить зависимости
    check_dependencies()

    logger.info("="*60)
    logger.info("🚀 Запуск AI Earning Orchestrator v6.0")
    logger.info("="*60)

    system = EarningSystemV6()

    try:
        asyncio.run(system.run())
    except KeyboardInterrupt:
        logger.info("\n👋 Остановка системы...")
    except Exception as e:
        logger.error(f"❌ Фатальная ошибка: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
import asyncio
import logging
import yaml
from typing import Optional, Dict
import os

logger = logging.getLogger(__name__)

try:
    from aiogram import Bot, Dispatcher, types, Router, F
    from aiogram.filters import Command
    from aiogram.types import Message
    AIOGRAM_AVAILABLE = True
except ImportError:
    AIOGRAM_AVAILABLE = False
    logger.warning("⚠️ aiogram не установлен. Telegram функциональность будет ограничена.")


class TelegramBotController:
    """Telegram Bot для управления агентом и уведомлений"""

    def __init__(self, config_path='config/telegram.yaml'):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
        except FileNotFoundError:
            logger.error(f"❌ Файл конфигурации {config_path} не найден.")
            self.config = {}
        except yaml.YAMLError as e:
            logger.error(f"❌ Ошибка парсинга YAML файла {config_path}: {e}")
            self.config = {}


        bot_token = os.getenv('TELEGRAM_BOT_TOKEN', self.config.get('bot_token', ''))

        if not AIOGRAM_AVAILABLE:
            logger.error("❌ aiogram не установлен. Установите: pip install aiogram")
            self.bot = None
            self.dp = None
            return

        if not bot_token or bot_token == 'YOUR_BOT_TOKEN_FROM_BOTFATHER':
            logger.warning("⚠️ Telegram Bot Token не настроен")
            self.bot = None
            self.dp = None
            return

        try:
            self.bot = Bot(token=bot_token)
            self.dp = Dispatcher()
            self.router = Router()
            self.allowed_chats = self.config.get('allowed_chat_ids', [])
            self.admin_chat_id = self.config.get('admin_chat_id', 0)

            self.platform_manager = None
            self.payment_handler = None
            self.analytics = None
            self.ml_optimizer = None
            self.performance_monitor = None
            self.executor = None
            self.arbitrage_agent = None
            self.mini_app = None
            self.orchestrator = None

            # Инициализировать Mini App
            if self.bot:
                try:
                    from telegram.mini_app import MiniAppController
                    self.mini_app = MiniAppController(self.bot)
                except Exception as e:
                    logger.warning(f"⚠️ Не удалось инициализировать Mini App: {e}")

            self._setup_handlers()
            self.dp.include_router(self.router)

            logger.info("✅ TelegramBotController v5.0 инициализирован")

        except Exception as e:
            logger.error(f"❌ Ошибка инициализации TelegramBotController: {e}")
            self.bot = None
            self.dp = None


    def set_dependencies(self, platform_manager=None, payment_handler=None, analytics=None,
                        ml_optimizer=None, performance_monitor=None, executor=None, arbitrage_agent=None,
                        pricing_tracker=None, platform_switcher=None, orchestrator=None):
        """Установить зависимости от других модулей"""
        self.platform_manager = platform_manager
        self.payment_handler = payment_handler
        self.analytics = analytics
        self.ml_optimizer = ml_optimizer
        self.performance_monitor = performance_monitor
        self.executor = executor
        self.arbitrage_agent = arbitrage_agent
        self.pricing_tracker = pricing_tracker
        self.platform_switcher = platform_switcher

        # Установить оркестратор для Mini App
        if self.mini_app and orchestrator:
            self.mini_app.set_orchestrator(orchestrator)

    def _setup_handlers(self):
        """Настроить команды бота"""

        @self.router.message(Command("start"))
        async def cmd_start(message: Message):
            if message.chat.id not in self.allowed_chats:
                await message.answer("❌ Доступ запрещен")
                return

            await message.answer(
                "🤖 <b>AI Earning Agent</b> запущен\n\n"
                "📊 <b>Команды:</b>\n"
                "/balance - текущие балансы\n"
                "/withdraw - вывести все средства\n"
                "/report - отчет за день\n"
                "/stats - статистика работы\n"
                "/stop - пауза выполнения\n"
                "/resume - возобновить работу\n"
                "/help - справка",
                parse_mode="HTML"
            )

        @self.router.message(Command("balance"))
        async def cmd_balance(message: Message):
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if self.platform_manager:
                    balances = self.platform_manager.get_all_balances()

                    text = "💰 <b>Балансы платформ:</b>\n\n"
                    total_rub = 0

                    for platform, balance in balances.items():
                        text += f"• {platform}: {balance:.2f}₽\n"
                        total_rub += balance

                    text += f"\n💵 <b>Всего:</b> {total_rub:.2f}₽"
                    text += f"\n💎 <b>~{total_rub / 85:.2f} USDT</b>"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PlatformManager не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /balance: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("withdraw"))
        async def cmd_withdraw(message: Message):
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if self.payment_handler:
                    await message.answer("💸 Начинаю аварийный вывод всех средств...")

                    result = self.payment_handler.force_withdraw_all()

                    text = "✅ <b>Аварийный вывод завершен:</b>\n\n"
                    for platform, status in result.items():
                        icon = "✅" if status.get('success') else "❌"
                        text += f"{icon} {platform}: {status.get('message', 'н/д')}\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PaymentHandler не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /withdraw: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("report"))
        async def cmd_report(message: Message):
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if self.analytics:
                    report = self.analytics.generate_daily_report()

                    text = f"📊 <b>Отчет за {report['date']}</b>\n\n"
                    text += f"💰 Заработано: {report['total_earned']:.2f}₽\n"
                    text += f"💎 В USDT: {report['total_earned_usdt']:.4f}\n"
                    text += f"📤 Выводов: {report['withdrawals_count']}\n"
                    text += f"✅ Задач выполнено: {report['tasks_completed']}\n"
                    text += f"⏱ Время работы: {report['work_hours']:.1f}ч\n"
                    text += f"📈 Лучшее задание: {report['best_task']}\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ Analytics не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /report: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("stats"))
        async def cmd_stats(message: Message):
            if message.chat.id not in self.allowed_chats:
                return

            await message.answer(
                "📊 <b>Статистика работы:</b>\n\n"
                "• Агент работает\n"
                "• Задания выполняются\n"
                "• Балансы отслеживаются",
                parse_mode="HTML"
            )

        @self.router.message(Command("optimize"))
        async def cmd_optimize(message: Message):
            """ML-рекомендация на завтра"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if self.ml_optimizer:
                    recommendations = self.ml_optimizer.get_optimization_recommendations()
                    schedule = self.ml_optimizer.predict_best_schedule()

                    text = "🧠 <b>ML-Оптимизация на завтра:</b>\n\n"
                    text += f"💡 {recommendations['recommendation']}\n"
                    text += f"🏆 Лучшая платформа: {recommendations['best_platform']}\n"
                    text += f"💰 Ожидаемый доход: {recommendations['expected_income']}₽/ч\n\n"
                    text += "⏰ <b>Топ-часы для работы:</b>\n"

                    for i, slot in enumerate(schedule[:5], 1):
                        text += f"{i}. {slot['hour']:02d}:00 - {slot['platform']} ({slot['predicted_income']:.0f}₽)\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ ML-оптимизатор не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /optimize: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("emergency"))
        async def cmd_emergency(message: Message):
            """Экстренная остановка и вывод всех средств"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                await message.answer("🚨 <b>ЭКСТРЕННЫЙ РЕЖИМ АКТИВИРОВАН</b>\n\nОстанавливаю все задания...", parse_mode="HTML")

                if self.executor:
                    self.executor.stop()

                await asyncio.sleep(2)
                await message.answer("⏸ Задания остановлены\n💸 Начинаю вывод всех средств...")

                if self.payment_handler:
                    result = self.payment_handler.force_withdraw_all()

                    text = "✅ <b>Экстренный вывод завершен:</b>\n\n"
                    for platform, status in result.items():
                        icon = "✅" if status.get('success') else "❌"
                        text += f"{icon} {platform}: {status.get('amount', 0):.2f}₽\n"

                    await message.answer(text, parse_mode="HTML")

                await message.answer("🛑 Система остановлена. Используйте /resume для возобновления.")

            except Exception as e:
                logger.error(f"Ошибка команды /emergency: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("logs"))
        async def cmd_logs(message: Message):
            """Последние 10 критических ошибок"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                args = message.text.split()[1:] if len(message.text.split()) > 1 else []
                log_type = args[0] if args else 'all'

                if self.performance_monitor:
                    alerts = self.performance_monitor.get_recent_alerts(10)

                    if not alerts:
                        await message.answer("✅ Нет критических ошибок")
                        return

                    text = f"📋 <b>Последние алерты ({log_type}):</b>\n\n"

                    for alert in alerts[-10:]:
                        level_icon = "🚨" if alert['level'] == 'CRITICAL' else "⚠️"
                        text += f"{level_icon} {alert['message']}\n"
                        text += f"   <i>{alert['timestamp']}</i>\n\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PerformanceMonitor не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /logs: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("scale"))
        async def cmd_scale(message: Message):
            """Добавить резервный аккаунт на платформу"""
            if message.chat.id not in self.allowed_chats:
                return

            await message.answer(
                "🔧 <b>Масштабирование</b>\n\n"
                "Эта функция позволит добавить резервные аккаунты.\n"
                "В текущей версии используется для планирования.\n\n"
                "Используйте dashboard.py для настройки аккаунтов.",
                parse_mode="HTML"
            )

        @self.router.message(Command("arbitrage"))
        async def cmd_arbitrage(message: Message):
            """Статистика и управление арбитражом"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'arbitrage_agent'):
                    stats = self.arbitrage_agent.get_stats()

                    status = "🟢 Включен" if stats['enabled'] else "🔴 Выключен"

                    text = f"📊 <b>Арбитражная статистика</b>\n\n"
                    text += f"Статус: {status}\n"
                    text += f"Сканирований: {stats['total_scans']}\n"
                    text += f"Найдено дублей: {stats['duplicates_found']}\n"
                    text += f"Исполнено цепочек: {stats['arbitrage_executed']}\n"
                    text += f"Активных цепочек: {stats['active_chains']}/{self.arbitrage_agent.max_active_chains}\n\n"
                    text += f"💰 Заработано сегодня: {stats['today_earned']:.2f}₽\n"
                    text += f"💵 Всего заработано: {stats['total_earned']:.2f}₽\n"
                    text += f"📈 Средний профит: {stats['avg_profit_per_chain']:.2f}₽/цепочка\n\n"
                    text += f"⚙️ Порог разницы: {self.arbitrage_agent.min_price_difference}%\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ ArbitrageAgent не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /arbitrage: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("arb_enable"))
        async def cmd_arb_enable(message: Message):
            """Включить арбитраж"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'arbitrage_agent'):
                self.arbitrage_agent.enable()
                await message.answer("✅ Арбитраж включен")
            else:
                await message.answer("⚠️ ArbitrageAgent не инициализирован")

        @self.router.message(Command("arb_disable"))
        async def cmd_arb_disable(message: Message):
            """Выключить арбитраж"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'arbitrage_agent'):
                self.arbitrage_agent.disable()
                await message.answer("🛑 Арбитраж выключен")
            else:
                await message.answer("⚠️ ArbitrageAgent не инициализирован")

        @self.router.message(Command("arb_scan"))
        async def cmd_arb_scan(message: Message):
            """Принудительное сканирование"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'arbitrage_agent'):
                    await message.answer("🔄 Запуск сканирования...")
                    opportunities = await self.arbitrage_agent.scan_for_duplicates()

                    if opportunities:
                        text = f"✅ Найдено {len(opportunities)} возможностей:\n\n"
                        for i, opp in enumerate(opportunities[:5], 1):
                            text += f"{i}. {', '.join(opp['platforms'])}\n"
                            text += f"   💰 Разница: {opp['price_difference_percent']}%\n"
                            text += f"   💵 Потенциал: +{opp['potential_profit']:.2f}₽\n\n"
                        await message.answer(text)
                    else:
                        await message.answer("😔 Арбитражные возможности не найдены")
                else:
                    await message.answer("⚠️ ArbitrageAgent не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /arb_scan: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("products"))
        async def cmd_products(message: Message):
            """Статистика фабрики продуктов"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'product_factory'):
                    stats = self.product_factory.get_stats()

                    status = "🟢 Включена" if stats['enabled'] else "🔴 Выключена"

                    text = f"📦 <b>AI Фабрика Продуктов</b>\n\n"
                    text += f"Статус: {status}\n"
                    text += f"Активных продуктов: {stats['active_products']}\n"
                    text += f"Всего продуктов: {stats['total_products']}\n"
                    text += f"Продаж сегодня: {stats['today_sales']}\n"
                    text += f"Всего продаж: {stats['total_sales']}\n\n"
                    text += f"💰 Доход сегодня: {stats['today_income']:.2f}₽\n"
                    text += f"💵 Всего заработано: {stats['total_income']:.2f}₽\n"
                    text += f"📈 Средняя цена: {stats['avg_price']:.2f}₽\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ ProductFactory не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /products: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("create_product"))
        async def cmd_create_product(message: Message):
            """Создать новый продукт"""
            if message.chat.id not in self.allowed_chats:
                return

            await message.answer(
                "🏭 <b>Создание продукта</b>\n\n"
                "Используйте формат:\n"
                "/create_product тип название\n\n"
                "Типы: excel, python, pdf, checklist\n\n"
                "Пример:\n"
                "/create_product excel Бюджет семьи 2025",
                parse_mode="HTML"
            )

        @self.router.message(Command("factory_enable"))
        async def cmd_factory_enable(message: Message):
            """Включить фабрику"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'product_factory'):
                self.product_factory.enable()
                await message.answer("✅ Фабрика продуктов включена")
            else:
                await message.answer("⚠️ ProductFactory не инициализирован")

        @self.router.message(Command("factory_disable"))
        async def cmd_factory_disable(message: Message):
            """Выключить фабрику"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'product_factory'):
                self.product_factory.disable()
                await message.answer("🛑 Фабрика продуктов выключена")
            else:
                await message.answer("⚠️ ProductFactory не инициализирован")

        @self.router.message(Command("reputation"))
        async def cmd_reputation(message: Message):
            """Статистика репутации и чатов"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'reputation_agent'):
                    stats = self.reputation_agent.get_stats()

                    status = "🟢 Включен" if stats['enabled'] else "🔴 Выключен"

                    text = f"💬 <b>AI Менеджер Репутации</b>\n\n"
                    text += f"Статус: {status}\n\n"
                    text += f"📊 <b>Рейтинги:</b>\n"
                    for platform, rating in stats['ratings'].items():
                        star = "⭐" if rating >= 4.9 else "⚠️" if rating < 4.5 else "✅"
                        text += f"• {platform}: {rating:.2f} {star}\n"

                    text += f"\n💬 <b>Статистика:</b>\n"
                    text += f"Всего сообщений: {stats['total_messages']}\n"
                    text += f"Автоответов: {stats['auto_replies']}\n"
                    text += f"Споров решено: {stats['disputes_resolved']}\n"
                    text += f"Отзывов собрано: {stats['reviews_collected']}\n"
                    text += f"Банов оспорено: {stats['bans_appealed']}\n"
                    text += f"\n📨 Непрочитано: {stats['unread_count']} сообщений\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ ReputationAgent не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /reputation: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("rep_enable"))
        async def cmd_rep_enable(message: Message):
            """Включить управление репутацией"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'reputation_agent'):
                self.reputation_agent.enable()
                await message.answer("✅ Управление репутацией включено")
            else:
                await message.answer("⚠️ ReputationAgent не инициализирован")

        @self.router.message(Command("rep_disable"))
        async def cmd_rep_disable(message: Message):
            """Выключить управление репутацией"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'reputation_agent'):
                self.reputation_agent.disable()
                await message.answer("🛑 Управление репутацией выключено")
            else:
                await message.answer("⚠️ ReputationAgent не инициализирован")

        @self.router.message(Command("pricing"))
        async def cmd_pricing(message: Message):
            """Дашборд доходности платформ"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'pricing_tracker'):
                    dashboard = self.pricing_tracker.format_live_dashboard()
                    await message.answer(dashboard, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PricingTracker не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /pricing: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("pricing_refresh"))
        async def cmd_pricing_refresh(message: Message):
            """Обновить метрики доходности"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'pricing_tracker'):
                    await message.answer("🔄 Обновление метрик...")
                    await self.pricing_tracker.collect_all_metrics()
                    dashboard = self.pricing_tracker.format_live_dashboard()
                    await message.answer(dashboard, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PricingTracker не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /pricing_refresh: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("switching"))
        async def cmd_switching(message: Message):
            """Статус автопереключения платформ"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'platform_switcher'):
                    stats = self.platform_switcher.get_stats()

                    status = "🟢 Включено" if stats['auto_switching_enabled'] else "🔴 Выключено"

                    text = f"🔄 <b>Автопереключение платформ</b>\n\n"
                    text += f"Статус: {status}\n"
                    text += f"Текущая платформа: {stats['current_platform'] or 'н/д'}\n"
                    text += f"Всего переключений: {stats['total_switches']}\n"
                    text += f"Переключений сегодня: {stats['switches_today']}\n"
                    text += f"💰 Доп. доход: {stats['total_saved_income']:.2f}₽\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PlatformSwitcher не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /switching: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("switching_enable"))
        async def cmd_switching_enable(message: Message):
            """Включить автопереключение"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'platform_switcher'):
                self.platform_switcher.enable()
                await message.answer("✅ Автопереключение платформ включено")
            else:
                await message.answer("⚠️ PlatformSwitcher не инициализирован")

        @self.router.message(Command("switching_disable"))
        async def cmd_switching_disable(message: Message):
            """Выключить автопереключение"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'platform_switcher'):
                self.platform_switcher.disable()
                await message.answer("🛑 Автопереключение платформ выключено")
            else:
                await message.answer("⚠️ PlatformSwitcher не инициализирован")

        @self.router.message(Command("heatmap"))
        async def cmd_heatmap(message: Message):
            """Показать тепловую карту доходности"""
            if message.chat.id not in self.allowed_chats:
                return

            try:
                if hasattr(self, 'pricing_tracker'):
                    self.pricing_tracker.build_heatmap()

                    text = "🗺️ <b>Тепловая карта доходности</b>\n\n"

                    # Показать топ-10 лучших комбинаций (платформа, час)
                    sorted_heatmap = sorted(
                        self.pricing_tracker.heatmap.items(),
                        key=lambda x: x[1],
                        reverse=True
                    )[:10]

                    text += "<code>Платформа    | Час  | Доход/ч</code>\n"
                    text += "<code>─────────────────────────────</code>\n"

                    for (platform, hour), income in sorted_heatmap:
                        platform_short = platform[:12].ljust(12)
                        text += f"<code>{platform_short} | {str(hour).rjust(2)}:00 | {str(int(income)).rjust(6)}₽</code>\n"

                    await message.answer(text, parse_mode="HTML")
                else:
                    await message.answer("⚠️ PricingTracker не инициализирован")

            except Exception as e:
                logger.error(f"Ошибка команды /heatmap: {e}")
                await message.answer(f"❌ Ошибка: {str(e)}")

        @self.router.message(Command("webapp"))
        async def cmd_webapp(message: Message):
            """Открыть Mini App"""
            if message.chat.id not in self.allowed_chats:
                return

            if hasattr(self, 'mini_app'):
                await self.mini_app.send_mini_app_button(message.chat.id)
            else:
                await message.answer("⚠️ Mini App не инициализировано")

        @self.router.message(Command("help"))
        async def cmd_help(message: Message):
            if message.chat.id not in self.allowed_chats:
                return

            await message.answer(
                "🤖 <b>AI Earning Agent - Справка</b>\n\n"
                "<b>Основные команды:</b>\n"
                "/start - запустить бота\n"
                "/balance - посмотреть балансы\n"
                "/withdraw - вывести все средства\n"
                "/report - отчет за день\n"
                "/stats - статистика\n"
                "/webapp - открыть веб-панель управления\n"
                "/stop - остановить агент\n"
                "/resume - возобновить работу\n\n"
                "<b>Арбитраж:</b>\n"
                "/arbitrage - статистика арбитража\n"
                "/arb_enable - включить\n"
                "/arb_disable - выключить\n"
                "/arb_scan - сканировать сейчас\n\n"
                "<b>Фабрика продуктов:</b>\n"
                "/products - статистика фабрики\n"
                "/create_product - создать продукт\n"
                "/factory_enable - включить\n"
                "/factory_disable - выключить\n\n"
                "<b>Управление репутацией:</b>\n"
                "/reputation - статистика и рейтинги\n"
                "/rep_enable - включить\n"
                "/rep_disable - выключить\n\n"
                "<b>Доходность и переключения:</b>\n"
                "/pricing - дашборд доходности\n"
                "/pricing_refresh - обновить метрики\n"
                "/switching - статус автопереключения\n"
                "/switching_enable - включить\n"
                "/switching_disable - выключить\n"
                "/heatmap - тепловая карта\n\n"
                "📝 Агент автоматически мониторит платформы и выполняет задания",
                parse_mode="HTML"
            )

    async def send_notification(self, text: str, chat_id: Optional[int] = None):
        """Отправить уведомление"""
        if not self.bot:
            logger.warning("⚠️ Telegram bot не инициализирован")
            return

        try:
            target_chat = chat_id or self.admin_chat_id

            if target_chat:
                await self.bot.send_message(target_chat, text, parse_mode="HTML")
                logger.info(f"✅ Уведомление отправлено в чат {target_chat}")
            else:
                logger.warning("⚠️ Chat ID не указан")

        except Exception as e:
            logger.error(f"❌ Ошибка отправки уведомления: {e}")

    def run_bot_async(self):
        """Запустить бота асинхронно в отдельном потоке"""
        if not self.bot or not self.dp:
            logger.warning("⚠️ Telegram bot не настроен, пропускаем запуск")
            return

        import threading

        def start():
            try:
                asyncio.run(self.dp.start_polling(self.bot))
            except Exception as e:
                logger.error(f"❌ Ошибка запуска бота: {e}")

        thread = threading.Thread(target=start, daemon=True)
        thread.start()
        logger.info("🤖 Telegram Bot запущен в фоновом режиме")

    async def shutdown(self):
        """Остановить бота"""
        if self.bot:
            await self.bot.session.close()
            logger.info("✅ Telegram Bot остановлен")
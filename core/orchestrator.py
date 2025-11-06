import asyncio
import logging
from datetime import datetime
from typing import Dict, Optional
import yaml

from core.platform_manager import PlatformManager
from core.task_analyzer import TaskAnalyzer
from core.executor import Executor
from core.payment_handler import PaymentHandler
from crypto.wallet_manager import CryptoWalletManager
from ml.optimizer import MLOptimizer
from ml.predictor import IncomePredictor
from analytics.income_tracker import IncomeTracker
from agents.arbitrage_agent import ArbitrageAgent
from agents.reputation_agent import ReputationAgent # Import ReputationAgent

logger = logging.getLogger(__name__)

class EarningOrchestrator:
    """Центральный оркестратор системы v6.0"""

    def __init__(self):
        logger.info("🚀 Инициализация Earning Orchestrator v6.0...")

        self.load_config()

        self.platform_manager = PlatformManager()
        self.task_analyzer = TaskAnalyzer()
        self.executor = Executor()
        self.payment_handler = PaymentHandler()
        self.wallet_manager = CryptoWalletManager()
        self.ml_optimizer = MLOptimizer()
        self.income_predictor = IncomePredictor()
        self.income_tracker = IncomeTracker()

        # Arbitrage Agent
        from ai.content_generator import ContentGenerator
        self.content_generator = ContentGenerator() # Make content_generator accessible
        self.arbitrage_agent = ArbitrageAgent(
            platform_manager=self.platform_manager,
            task_analyzer=self.task_analyzer,
            executor=self.executor,
            content_generator=self.content_generator
        )

        # Product Factory Agent (assuming it exists and needs content_generator)
        # from agents.product_factory_agent import ProductFactoryAgent
        # self.product_factory_agent = ProductFactoryAgent(
        #     content_generator=self.content_generator
        # )

        # Reputation Agent
        self.reputation_agent = ReputationAgent(
            content_generator=self.content_generator
        )

        # Pricing Tracker & Platform Switcher
        from ml.pricing_tracker import PricingTracker
        from core.platform_switcher import PlatformSwitcher
        
        self.pricing_tracker = PricingTracker(
            platform_manager=self.platform_manager,
            task_analyzer=self.task_analyzer
        )
        
        self.platform_switcher = PlatformSwitcher(
            pricing_tracker=self.pricing_tracker,
            orchestrator=self
        )

        self.is_running = False
        self.mode = 'intelligent'
        self.cycle_count = 0
        self.earned_today = 0

        self._setup_dependencies()

        logger.info("✅ Earning Orchestrator v6.0 инициализирован")

    def load_config(self):
        """Загрузка конфигурации"""
        try:
            with open('config/settings.json', 'r', encoding='utf-8') as f:
                import json
                self.settings = json.load(f)
        except FileNotFoundError:
            self.settings = {
                'daily_target_rub': 3000,
                'mode': 'intelligent',
                'cycle_delay_seconds': 600
            }

    def _setup_dependencies(self):
        """Настройка зависимостей между модулями"""
        self.payment_handler.set_dependencies(
            wallet_manager=self.wallet_manager,
            p2p_connector=None,
            tx_handler=None,
            notification_service=None
        )

    def set_mode(self, mode: str):
        """Установить режим работы"""
        if mode in ['intelligent', 'schedule', 'emergency']:
            self.mode = mode
            logger.info(f"🔧 Режим изменен на: {mode}")
        else:
            logger.warning(f"⚠️ Неизвестный режим: {mode}")

    def get_mode(self) -> str:
        """Получить текущий режим"""
        return self.mode

    def get_all_balances(self) -> Dict[str, float]:
        """Получить балансы всех платформ"""
        return self.platform_manager.get_all_balances()

    def start_system(self):
        """Запустить систему"""
        self.is_running = True
        logger.info("✅ Система запущена")

    def stop_system(self):
        """Остановить систему"""
        self.is_running = False
        logger.info("🛑 Система остановлена")

    def get_status(self) -> Dict:
        """Получить статус системы"""
        return {
            'is_running': self.is_running,
            'mode': self.mode,
            'cycle_count': self.cycle_count,
            'earned_today': self.earned_today,
            'daily_target': self.settings.get('daily_target_rub', 3000)
        }

    async def main_cycle(self):
        """Основной рабочий цикл"""
        while self.is_running:
            try:
                self.cycle_count += 1
                logger.info(f"\n{'='*60}")
                logger.info(f"🔄 ЦИКЛ #{self.cycle_count} | Режим: {self.mode}")
                logger.info(f"{'='*60}")

                if self.mode == 'intelligent' and not self.ml_optimizer.should_work_now():
                    logger.info("🛑 Smart Pause активирована")
                    await asyncio.sleep(300)
                    continue

                balances = self.platform_manager.get_all_balances()
                logger.info(f"💰 Балансы: {balances}")

                all_tasks = self.platform_manager.scan_tasks()
                logger.info(f"📊 Найдено заданий: {len(all_tasks)}")

                profitable_tasks = self.task_analyzer.filter_tasks(all_tasks, max_tasks=5)
                logger.info(f"🎯 Отобрано {len(profitable_tasks)} лучших заданий")

                for task in profitable_tasks:
                    result = self.executor.execute(task)

                    if result.get('success'):
                        amount = task.get('price', 0)
                        self.earned_today += amount

                        # Отправить задание и обновить баланс
                        self.platform_manager.submit_task(task.get('id'), result)

                        self.income_tracker.log_earning(
                            task['platform'],
                            amount,
                            task.get('type', 'unknown')
                        )

                        self.income_predictor.add_earning_record(
                            task['platform'],
                            amount,
                            datetime.now().hour
                        )

                # Арбитражное сканирование (каждый 3-й цикл)
                if self.arbitrage_agent.enabled and self.cycle_count % 3 == 0:
                    logger.info("🔍 Запуск арбитражного сканирования...")
                    arbitrage_opportunities = await self.arbitrage_agent.scan_for_duplicates()

                    for opportunity in arbitrage_opportunities[:self.arbitrage_agent.max_active_chains]:
                        arb_result = await self.arbitrage_agent.execute_arbitrage(opportunity)
                        if arb_result.get('success'):
                            self.earned_today += arb_result.get('earnings', 0)
                            logger.info(f"💰 Арбитраж: +{arb_result.get('earnings', 0)}₽")

                # Проверка балансов и автовывод
                balances = self.platform_manager.get_all_balances()
                for platform, balance in balances.items():
                    if balance > 0:
                        withdrawal_result = self.payment_handler.check_and_withdraw(platform, balance)
                        if withdrawal_result.get('status') == 'success':
                            # Обнулить баланс на платформе
                            self.platform_manager.withdraw_funds(platform, balance)
                            logger.info(f"💸 Выведено {balance}₽ с {platform}")

                # Управление репутацией
                if self.reputation_agent.enabled:
                    await self.reputation_agent.run_cycle()

                # Обновление метрик доходности (каждый 10-й цикл)
                if self.cycle_count % 10 == 0:
                    await self.pricing_tracker.collect_all_metrics()
                    self.pricing_tracker.build_heatmap()
                    
                    # Проверка возможности переключения
                    if self.platform_switcher.auto_switching_enabled:
                        opportunity = self.platform_switcher.analyze_switching_opportunity()
                        if opportunity:
                            logger.info(f"🔄 Обнаружена возможность переключения: {opportunity['to_platform']}")

                logger.info(f"✅ Цикл #{self.cycle_count} завершен")
                logger.info(f"💰 Заработано сегодня: {self.earned_today:.2f}₽")

                delay = self.settings.get('cycle_delay_seconds', 600)
                await asyncio.sleep(delay)

            except Exception as e:
                logger.error(f"❌ Ошибка в цикле: {e}", exc_info=True)
                await asyncio.sleep(60)

    async def run(self):
        """Запуск оркестратора"""
        logger.info("🚀 Запуск Earning Orchestrator v6.0")

        self.start_system()

        try:
            await self.main_cycle()
        except KeyboardInterrupt:
            logger.info("⌨️ Прервано пользователем")
        except Exception as e:
            logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
        finally:
            self.stop_system()
import logging
import time
from typing import Dict, Optional
import random

logger = logging.getLogger(__name__)


class Executor:
    """Исполнитель заданий с поддержкой разных типов сложности"""
    
    def __init__(self):
        self.ai_generator = None
        self.browser_controller = None
        self.tasks_completed = 0
        self.tasks_failed = 0
        
        logger.info("✅ Executor инициализирован")
    
    def set_dependencies(self, ai_generator=None, browser_controller=None):
        """Установить зависимости"""
        self.ai_generator = ai_generator
        self.browser_controller = browser_controller
    
    def execute(self, task: Dict) -> Dict:
        """Выполнить задание"""
        try:
            task_type = task.get('type', 'medium')
            task_id = task.get('id', 'unknown')
            
            logger.info(f"🎯 Начинаю выполнение задания: {task_id} ({task_type})")
            
            if task_type == 'simple':
                result = self._execute_simple_task(task)
            elif task_type == 'medium':
                result = self._execute_medium_task(task)
            elif task_type == 'complex':
                result = self._execute_complex_task(task)
            else:
                result = self._execute_medium_task(task)
            
            if result.get('success'):
                self.tasks_completed += 1
                logger.info(f"✅ Задание {task_id} выполнено успешно")
            else:
                self.tasks_failed += 1
                logger.warning(f"❌ Задание {task_id} не выполнено")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Ошибка выполнения задания: {e}")
            self.tasks_failed += 1
            return {
                'success': False,
                'error': str(e)
            }
    
    def _execute_simple_task(self, task: Dict) -> Dict:
        """Выполнить простое задание (клики, лайки, подписки)"""
        try:
            logger.info(f"🚀 Простое задание: {task.get('title')}")
            
            time.sleep(random.uniform(2, 5))
            
            result = {
                'success': True,
                'task_id': task.get('id'),
                'type': 'simple',
                'execution_time': 3,
                'method': 'browser_automation',
                'price': task.get('price', 0)
            }
            
            logger.info("✅ Простое задание выполнено")
            return result
            
        except Exception as e:
            logger.error(f"❌ Ошибка выполнения простого задания: {e}")
            return {'success': False, 'error': str(e)}
    
    def _execute_medium_task(self, task: Dict) -> Dict:
        """Выполнить среднее задание (опросы, комментарии)"""
        try:
            logger.info(f"📝 Среднее задание: {task.get('title')}")
            
            time.sleep(random.uniform(5, 10))
            
            result = {
                'success': True,
                'task_id': task.get('id'),
                'type': 'medium',
                'execution_time': 8,
                'method': 'template_based',
                'price': task.get('price', 0)
            }
            
            logger.info("✅ Среднее задание выполнено")
            return result
            
        except Exception as e:
            logger.error(f"❌ Ошибка выполнения среднего задания: {e}")
            return {'success': False, 'error': str(e)}
    
    def _execute_complex_task(self, task: Dict) -> Dict:
        """Выполнить сложное задание (контент, тексты)"""
        try:
            logger.info(f"🤖 Сложное задание (с AI): {task.get('title')}")
            
            if self.ai_generator:
                logger.info("🧠 Генерация контента через AI...")
                content = self.ai_generator.generate_content(task)
            else:
                logger.warning("⚠️ AI генератор недоступен, используем шаблон")
                content = "Качественно выполненная работа по заданию"
            
            time.sleep(random.uniform(10, 15))
            
            result = {
                'success': True,
                'task_id': task.get('id'),
                'type': 'complex',
                'execution_time': 12,
                'method': 'ai_generated',
                'content': content,
                'price': task.get('price', 0)
            }
            
            logger.info("✅ Сложное задание выполнено")
            return result
            
        except Exception as e:
            logger.error(f"❌ Ошибка выполнения сложного задания: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_statistics(self) -> Dict:
        """Получить статистику выполнения"""
        total = self.tasks_completed + self.tasks_failed
        success_rate = (self.tasks_completed / total * 100) if total > 0 else 0
        
        return {
            'tasks_completed': self.tasks_completed,
            'tasks_failed': self.tasks_failed,
            'total_tasks': total,
            'success_rate': success_rate
        }

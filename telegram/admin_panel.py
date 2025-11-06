import logging
import yaml
from datetime import datetime, timedelta
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class AdminPanel:
    """Админ-панель с ID-аутентификацией и PIN-кодом"""
    
    def __init__(self, config_path: str = 'config/admin.yaml'):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.admin_id = self.config['admin']['admin_id']
        self.pin_code = self.config['admin']['pin_code']
        self.max_attempts = self.config['admin']['max_pin_attempts']
        self.lockout_duration = self.config['admin']['lockout_duration_minutes']
        
        self.failed_attempts: Dict[int, int] = {}
        self.lockout_until: Dict[int, datetime] = {}
        self.admin_actions_log = []
        
        logger.info("✅ AdminPanel инициализирован")
    
    def is_admin(self, user_id: int) -> bool:
        """Проверка является ли пользователь администратором"""
        return user_id == self.admin_id
    
    def is_locked_out(self, user_id: int) -> bool:
        """Проверка блокировки после неудачных попыток"""
        if user_id in self.lockout_until:
            if datetime.now() < self.lockout_until[user_id]:
                return True
            else:
                del self.lockout_until[user_id]
                self.failed_attempts[user_id] = 0
        return False
    
    def verify_pin(self, user_id: int, pin: str) -> bool:
        """Проверка PIN-кода"""
        if not self.is_admin(user_id):
            logger.warning(f"⚠️ Попытка доступа от не-админа: {user_id}")
            return False
        
        if self.is_locked_out(user_id):
            lockout_time = self.lockout_until[user_id]
            remaining = (lockout_time - datetime.now()).seconds // 60
            logger.warning(f"🔒 Админ заблокирован. Осталось {remaining} минут")
            return False
        
        if pin == self.pin_code:
            self.failed_attempts[user_id] = 0
            logger.info(f"✅ PIN-код подтвержден для админа {user_id}")
            return True
        else:
            self.failed_attempts[user_id] = self.failed_attempts.get(user_id, 0) + 1
            logger.warning(f"❌ Неверный PIN. Попытка {self.failed_attempts[user_id]}/{self.max_attempts}")
            
            if self.failed_attempts[user_id] >= self.max_attempts:
                self.lockout_until[user_id] = datetime.now() + timedelta(minutes=self.lockout_duration)
                logger.error(f"🔒 Админ заблокирован на {self.lockout_duration} минут")
            
            return False
    
    def log_action(self, user_id: int, action: str, details: str = ""):
        """Логирование действий администратора"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'action': action,
            'details': details
        }
        self.admin_actions_log.append(log_entry)
        logger.info(f"📝 Админ-действие: {action} | {details}")
    
    def get_remaining_attempts(self, user_id: int) -> int:
        """Сколько попыток осталось"""
        return self.max_attempts - self.failed_attempts.get(user_id, 0)
    
    def get_lockout_time(self, user_id: int) -> Optional[int]:
        """Время до разблокировки в минутах"""
        if user_id in self.lockout_until:
            remaining = (self.lockout_until[user_id] - datetime.now()).seconds // 60
            return max(0, remaining)
        return None
    
    def export_logs(self) -> str:
        """Экспорт логов админских действий"""
        if not self.admin_actions_log:
            return "Логов пока нет"
        
        export = "📊 ЛОГИ АДМИНСКИХ ДЕЙСТВИЙ\n\n"
        for entry in self.admin_actions_log[-50:]:
            export += f"🕒 {entry['timestamp']}\n"
            export += f"   {entry['action']}\n"
            if entry['details']:
                export += f"   Детали: {entry['details']}\n"
            export += "\n"
        
        return export

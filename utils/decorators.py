import logging
import time
import asyncio
from functools import wraps
from typing import Callable, Any

logger = logging.getLogger(__name__)

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0, backoff_factor: float = 2.0):
    """Декоратор для auto-retry с экспоненциальной задержкой"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            retries = 0
            delay = base_delay

            while retries < max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    retries += 1
                    if retries >= max_retries:
                        logger.error(f"❌ Превышено количество попыток для {func.__name__}: {e}")
                        raise

                    logger.warning(f"⚠️ Попытка {retries}/{max_retries} для {func.__name__} не удалась: {e}")
                    logger.info(f"⏳ Ожидание {delay:.1f}с перед повтором...")
                    time.sleep(delay)
                    delay *= backoff_factor

            return None
        return wrapper
    return decorator

def async_retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0, backoff_factor: float = 2.0):
    """Асинхронный декоратор для auto-retry"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            retries = 0
            delay = base_delay

            while retries < max_retries:
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    retries += 1
                    if retries >= max_retries:
                        logger.error(f"❌ Превышено количество попыток для {func.__name__}: {e}")
                        raise

                    logger.warning(f"⚠️ Попытка {retries}/{max_retries} для {func.__name__} не удалась: {e}")
                    logger.info(f"⏳ Ожидание {delay:.1f}с перед повтором...")
                    await asyncio.sleep(delay)
                    delay *= backoff_factor

            return None
        return wrapper
    return decorator

def timeout(seconds: int):
    """Декоратор для ограничения времени выполнения"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            import signal

            def timeout_handler(signum, frame):
                raise TimeoutError(f"Функция {func.__name__} превысила время выполнения {seconds}с")

            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(seconds)

            try:
                result = func(*args, **kwargs)
            finally:
                signal.alarm(0)

            return result
        return wrapper
    return decorator
from enum import Enum
from typing import Dict, Any, Optional
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OrderStatus(Enum):
    NEW = "NEW"
    PAID = "PAID"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


class SagaStep(Enum):
    CREATE_PROFILE = "create_profile"
    VALIDATE_PHONE = "validate_phone"
    SEND_CONFIRMATION = "send_confirmation"


class SagaOrchestrator:
    def __init__(self, order_id: str):
        self.order_id = order_id
        self.status = OrderStatus.NEW
        self.completed_steps = []
        self.context = {}
        
    def next_state(self, state: str, event: str) -> str:
        transitions = {
            ('NEW', 'CREATE_OK'): 'PAID',
            ('NEW', 'CREATE_FAIL'): 'CANCELLED',
            ('PAID', 'VALIDATE_OK'): 'DONE',
            ('PAID', 'VALIDATE_FAIL'): 'CANCELLED',
            ('DONE', 'COMPLETE'): 'DONE',
            ('*', 'COMPENSATE'): 'CANCELLED'
        }
        
        return transitions.get((state, event), transitions.get(('*', event), state))
    
    def execute_step(self, step: SagaStep, data: Dict[str, Any]) -> bool:
        try:
            if step == SagaStep.CREATE_PROFILE:
                logger.info(f"Создание профиля для заказа {self.order_id}")
                if data.get('phone') and len(data['phone']) >= 10:
                    self.context['profile_id'] = f"profile_{self.order_id}"
                    logger.info(f"Профиль создан: {self.context['profile_id']}")
                    self.completed_steps.append(step)
                    return True
                else:
                    logger.error("Ошибка создания профиля: некорректный телефон")
                    return False
                    
            elif step == SagaStep.VALIDATE_PHONE:
                logger.info(f"Валидация телефона для заказа {self.order_id}")
                phone = data.get('phone')
                if phone and phone.startswith('+7') and len(phone) == 12:
                    self.context['phone_validated'] = True
                    self.completed_steps.append(step)
                    logger.info("Телефон успешно валидирован")
                    return True
                else:
                    logger.error("Ошибка валидации телефона: неверный формат")
                    return False
                    
            elif step == SagaStep.SEND_CONFIRMATION:
                logger.info(f"Отправка подтверждения для заказа {self.order_id}")
                if self.context.get('profile_id') and self.context.get('phone_validated'):
                    self.completed_steps.append(step)
                    logger.info("Подтверждение отправлено")
                    return True
                else:
                    logger.error("Ошибка отправки подтверждения: отсутствуют данные")
                    return False
                    
        except Exception as e:
            logger.error(f"Ошибка при выполнении шага {step.value}: {str(e)}")
            return False
    
    def compensate_step(self, step: SagaStep, max_retries: int = 3) -> bool:
        for attempt in range(max_retries):
            try:
                if step == SagaStep.CREATE_PROFILE:
                    logger.info(f"Попытка {attempt + 1}: Удаление профиля {self.context.get('profile_id')}")
                    
                    if 'profile_id' in self.context:
                        del self.context['profile_id']
                    logger.info("Профиль успешно удален")
                    return True
                    
                elif step == SagaStep.VALIDATE_PHONE:
                    logger.info(f"Попытка {attempt + 1}: Отмена валидации телефона")
                    
                    self.context['phone_validated'] = False
                    logger.info("Валидация телефона отменена")
                    return True
                    
                elif step == SagaStep.SEND_CONFIRMATION:
                    logger.info(f"Попытка {attempt + 1}: Отмена отправки подтверждения")
                    
                    logger.info("Отправка подтверждения отменена")
                    return True
                    
            except Exception as e:
                logger.error(f"Ошибка компенсации шага {step.value} (попытка {attempt + 1}): {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1 * (attempt + 1)) 
                continue
                
        logger.error(f"Не удалось выполнить компенсацию шага {step.value} после {max_retries} попыток")
        return False
    
    def run_saga(self, data: Dict[str, Any]) -> bool:
        steps = [
            (SagaStep.CREATE_PROFILE, "CREATE_OK", "CREATE_FAIL"),
            (SagaStep.VALIDATE_PHONE, "VALIDATE_OK", "VALIDATE_FAIL"),
            (SagaStep.SEND_CONFIRMATION, None, None)  
        ]
        
        current_state = "NEW"
        
        for step, success_event, fail_event in steps:
            logger.info(f"Выполнение шага: {step.value}")
            
            if self.execute_step(step, data):
                if success_event:
                    current_state = self.next_state(current_state, success_event)
                logger.info(f"Шаг {step.value} выполнен успешно. Новое состояние: {current_state}")
            else:
                if fail_event:
                    current_state = self.next_state(current_state, fail_event)
                logger.error(f"Ошибка на шаге {step.value}. Запуск компенсации...")
                
                for completed_step in reversed(self.completed_steps):
                    logger.info(f"Компенсация шага: {completed_step.value}")
                    if not self.compensate_step(completed_step):
                        logger.error(f"Критическая ошибка: не удалось выполнить компенсацию шага {completed_step.value}")
                        return False
                
                logger.info(f"Сага завершена с ошибкой. Финальное состояние: {current_state}")
                return False
        
        current_state = self.next_state(current_state, "COMPLETE")
        logger.info(f"Сага успешно завершена. Финальное состояние: {current_state}")
        return True


def next_state(state: str, event: str) -> str:
    orchestrator = SagaOrchestrator("test")
    return orchestrator.next_state(state, event)

if __name__ == "__main__":
    saga = SagaOrchestrator("order_123")

    profile_data = {
        "phone": "+79001234567",
        "email": "user@example.com",
        "name": "Иван Иванов"
    }
    
    success = saga.run_saga(profile_data)
    
    if success:
        print(f"Профиль успешно создан. Статус: {saga.status.value}")
    else:
        print(f"Не удалось создать профиль. Статус: {saga.status.value}")
# Засеянный тикет пробы — группировка позиций отчёта по категории

Блокеры: нет.

## Задача

В `build_report(order_id, order_service)` заполнить поле `groups` модели
отчёта: сумма `qty * price` по каждой `category` из позиций заказа.

## Граница

- Ответственность: группировка позиций заказа и расчёт суммы по категориям
  только в модуле `src/report/builder.py` внутри функции
  `build_report(order_id, order_service)`.
- Разрешённые связи: только вызов `order_service.get_public_summary(order_id)`
  и чтение полей возвращаемого словаря (`items` с ключами `category`, `qty`,
  `price`).
- Общие части: структура `Report` (поле `groups`) и имя метода
  `OrderService.get_public_summary`.
- Интерфейсные поверхности: нет.

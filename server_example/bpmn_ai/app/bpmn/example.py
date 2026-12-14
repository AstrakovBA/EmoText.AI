example_process = {
    "process_name": "Оформление заказа",

    "nodes": [
        {
            "id": "start",
            "type": "start_event",
            "name": "Начало"
        },
        {
            "id": "create_order",
            "type": "task",
            "name": "Оформить заказ"
        },
        {
            "id": "check_stock",
            "type": "task",
            "name": "Проверить наличие товара"
        },
        {
            "id": "stock_check",
            "type": "exclusive_gateway",
            "name": "Товар есть?"
        },
        {
            "id": "payment",
            "type": "task",
            "name": "Оплатить заказ"
        },
        {
            "id": "payment_check",
            "type": "exclusive_gateway",
            "name": "Оплата успешна?"
        },
        {
            "id": "confirm_order",
            "type": "task",
            "name": "Подтвердить заказ"
        },
        {
            "id": "no_stock",
            "type": "task",
            "name": "Сообщить об отсутствии товара"
        },
        {
            "id": "payment_error",
            "type": "task",
            "name": "Сообщить об ошибке оплаты"
        },
        {
            "id": "end",
            "type": "end_event",
            "name": "Конец"
        }
    ],

    "edges": [
        {
            "source": "start",
            "target": "create_order"
        },
        {
            "source": "create_order",
            "target": "check_stock"
        },
        {
            "source": "check_stock",
            "target": "stock_check"
        },
        {
            "source": "stock_check",
            "target": "payment",
            "condition": "Да"
        },
        {
            "source": "stock_check",
            "target": "no_stock",
            "condition": "Нет"
        },
        {
            "source": "payment",
            "target": "payment_check"
        },
        {
            "source": "payment_check",
            "target": "confirm_order",
            "condition": "Да"
        },
        {
            "source": "payment_check",
            "target": "payment_error",
            "condition": "Нет"
        },
        {
            "source": "confirm_order",
            "target": "end"
        },
        {
            "source": "no_stock",
            "target": "end"
        },
        {
            "source": "payment_error",
            "target": "end"
        }
    ]
}
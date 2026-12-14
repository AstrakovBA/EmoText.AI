from app.services.bpmn_service import BPMNService
from app.bpmn.generator import generate_bpmn_xml

def main():

    description = """
    Клиент оформляет заказ в интернет-магазине.
    Система проверяет наличие товара.
    Если товар есть, клиент оплачивает заказ.
    Если оплата успешна, система подтверждает заказ.
    Если товара нет, клиент получает сообщение об отсутствии товара.
    Если оплата не прошла, клиент получает сообщение об ошибке оплаты.
    """

    service = BPMNService()

    process = service.generate_process(description)
    xml = generate_bpmn_xml(process)

    with open("generated_by_ai.bpmn", "w", encoding="utf-8") as file:
        file.write(xml)

    print("\nBPMN XML успешно создан:")
    print("generated_by_ai.bpmn")
    print("Название процесса:")
    print(process.process_name)

    print("\nЭлементы:")

    for node in process.nodes:
        print(
            f"{node.id}: "
            f"{node.type} — "
            f"{node.name}"
        )

    print("\nСвязи:")

    for edge in process.edges:
        print(
            f"{edge.source} -> {edge.target} "
            f"[{edge.condition}]"
        )


if __name__ == "__main__":
    main()
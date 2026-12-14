import json

import pytest

from app.services.bpmn_service import BPMNService
from app.bpmn.schema import BPMNCheckResult


class FakeLLM:

    def __init__(self, response):
        self.response = response

    def generate(self, prompt):
        return self.response


def test_generate_process():

    response = json.dumps({
        "process_name": "Заказ товара",

        "nodes": [
            {
                "id": "StartEvent_1",
                "type": "start_event",
                "name": "Начало"
            },
            {
                "id": "Task_1",
                "type": "task",
                "name": "Оформить заказ"
            },
            {
                "id": "EndEvent_1",
                "type": "end_event",
                "name": "Конец"
            }
        ],

        "edges": [
            {
                "source": "StartEvent_1",
                "target": "Task_1"
            },
            {
                "source": "Task_1",
                "target": "EndEvent_1"
            }
        ]
    })

    service = BPMNService()

    service.llm = FakeLLM(response)

    result = service.generate_process(
        "Клиент оформляет заказ."
    )

    assert result.process_name == "Заказ товара"
    assert len(result.nodes) == 3
    assert len(result.edges) == 2


def test_extract_json_from_markdown():

    response = """
        ```json
        {
            "process_name": "Тест"
        }
        ```
        """

    result = BPMNService._extract_json(
        response
    )

    data = json.loads(result)

    assert data == {
        "process_name": "Тест"
    }

def test_invalid_json():

    service = BPMNService()

    service.llm = FakeLLM(
        "Это не JSON"
    )

    with pytest.raises(ValueError):

        service.generate_process(
            "Клиент оформляет заказ."
        )

def test_check_process():

    response = json.dumps({
        "valid": True,
        "errors": [],
        "warnings": [],
        "suggestions": []
    })

    service = BPMNService()

    service.llm = FakeLLM(response)

    result = service.check_process(
        "<bpmn:definitions></bpmn:definitions>",
        "Клиент оформляет заказ."
    )

    assert result.valid is True
    assert result.errors == []
    assert result.warnings == []
    assert result.suggestions == []

class PromptCaptureLLM:

    def __init__(self, response):
        self.response = response
        self.last_prompt = None

    def generate(self, prompt):
        self.last_prompt = prompt
        return self.response


def test_check_process_uses_description():

    response = json.dumps({
        "valid": True,
        "errors": [],
        "warnings": [],
        "suggestions": []
    })

    service = BPMNService()

    fake_llm = PromptCaptureLLM(response)
    service.llm = fake_llm

    description = (
        "Клиент оформляет заказ. "
        "Система проверяет наличие товара."
    )

    service.check_process(
        "<bpmn:definitions></bpmn:definitions>",
        description
    )

    assert description in fake_llm.last_prompt


def test_extract_xml_from_markdown():

    response = """
    ```xml
    <?xml version="1.0" encoding="UTF-8"?>
    <bpmn:definitions>
        <bpmn:process id="Process_1"/>
    </bpmn:definitions>
    ```
    """

    result = BPMNService._extract_xml(response)

    assert result.startswith("<?xml")
    assert "<bpmn:definitions>" in result
    assert "<bpmn:process id=\"Process_1\"/>" in result


def test_extract_xml_without_declaration():

    response = """
    Some explanation.

    <bpmn:definitions>
        <bpmn:process id="Process_1"/>
    </bpmn:definitions>
    """

    result = BPMNService._extract_xml(response)

    assert result.startswith("<bpmn:definitions")
    assert "<bpmn:process id=\"Process_1\"/>" in result

def test_fix_process_returns_xml():

    response = """
    ```xml
    <?xml version="1.0" encoding="UTF-8"?>
    <bpmn:definitions>
        <bpmn:process id="Process_1"/>
    </bpmn:definitions>
    ```
    """

    service = BPMNService()

    service.llm = FakeLLM(response)

    check_result = {
        "valid": False,
        "errors": ["Отсутствует конечное событие"],
        "warnings": [],
        "suggestions": []
    }

    result = service.fix_process(
        "<bpmn:definitions></bpmn:definitions>",
        BPMNCheckResult(**check_result)
    )

    assert result.startswith("<?xml")
    assert "<bpmn:definitions>" in result
    assert "<bpmn:process id=\"Process_1\"/>" in result


def test_fix_process_rejects_empty_response():

    service = BPMNService()

    service.llm = FakeLLM("Не удалось исправить модель.")

    check_result = BPMNCheckResult(
        valid=False,
        errors=["Ошибка BPMN"],
        warnings=[],
        suggestions=[]
    )

    with pytest.raises(ValueError, match="не вернул исправленную BPMN-модель"):

        service.fix_process(
            "<bpmn:definitions></bpmn:definitions>",
            check_result
        )


def test_fix_process_rejects_invalid_xml():

    service = BPMNService()

    service.llm = FakeLLM(
        "```xml\n<invalid>test</invalid>\n```"
    )

    check_result = BPMNCheckResult(
        valid=False,
        errors=["Ошибка BPMN"],
        warnings=[],
        suggestions=[]
    )

    with pytest.raises(
        ValueError,
        match="не вернул исправленную BPMN-модель"
    ):

        service.fix_process(
            "<bpmn:definitions></bpmn:definitions>",
            check_result
        )
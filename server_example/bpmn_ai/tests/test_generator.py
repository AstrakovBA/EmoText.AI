from xml.etree import ElementTree

from app.bpmn.schema import BPMNProcess, Node, Edge
from app.bpmn.generator import generate_bpmn_xml


def create_simple_process():
    return BPMNProcess(
        process_name="Заказ товара",
        nodes=[
            Node(
                id="StartEvent_1",
                type="start_event",
                name="Начало"
            ),
            Node(
                id="Task_1",
                type="task",
                name="Оформить заказ"
            ),
            Node(
                id="EndEvent_1",
                type="end_event",
                name="Конец"
            )
        ],
        edges=[
            Edge(
                source="StartEvent_1",
                target="Task_1"
            ),
            Edge(
                source="Task_1",
                target="EndEvent_1"
            )
        ]
    )


def test_generate_bpmn_xml():
    process = create_simple_process()

    xml = generate_bpmn_xml(process)

    assert isinstance(xml, str)
    assert "<bpmn:definitions" in xml
    assert "<bpmn:process" in xml


def test_generated_xml_is_valid():
    process = create_simple_process()

    xml = generate_bpmn_xml(process)

    ElementTree.fromstring(xml)


def test_generated_xml_contains_nodes():
    process = create_simple_process()

    xml = generate_bpmn_xml(process)

    assert "StartEvent_1" in xml
    assert "Task_1" in xml
    assert "EndEvent_1" in xml


def test_generated_xml_contains_end_event():
    process = create_simple_process()

    xml = generate_bpmn_xml(process)

    assert "EndEvent_1" in xml
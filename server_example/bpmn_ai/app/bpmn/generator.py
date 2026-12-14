import xml.etree.ElementTree as ET
from xml.dom import minidom

from .schema import BPMNProcess


BPMN_NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"
BPMNDI_NS = "http://www.omg.org/spec/BPMN/20100524/DI"
DC_NS = "http://www.omg.org/spec/DD/20100524/DC"
DI_NS = "http://www.omg.org/spec/DD/20100524/DI"


ET.register_namespace("bpmn", BPMN_NS)
ET.register_namespace("bpmndi", BPMNDI_NS)
ET.register_namespace("dc", DC_NS)
ET.register_namespace("di", DI_NS)


def calculate_positions(process: BPMNProcess):
    """
    Автоматически рассчитывает координаты элементов BPMN.
    """

    positions = {}

    start_x = 100
    start_y = 300

    horizontal_gap = 180
    vertical_gap = 100

    # -------------------------------------------------
    # Создаём словарь исходящих связей
    # -------------------------------------------------

    outgoing = {}

    for node in process.nodes:
        outgoing[node.id] = []

    for edge in process.edges:
        if edge.source in outgoing:
            outgoing[edge.source].append(edge.target)

    # -------------------------------------------------
    # Находим стартовый элемент
    # -------------------------------------------------

    start_node = None

    for node in process.nodes:
        if node.type == "start_event":
            start_node = node
            break

    if start_node is None:
        raise ValueError("В процессе отсутствует start_event")

    # -------------------------------------------------
    # Определяем уровни элементов
    # -------------------------------------------------

    levels = {
        start_node.id: 0
    }

    queue = [start_node.id]

    while queue:

        current = queue.pop(0)

        current_level = levels[current]

        for next_node in outgoing.get(current, []):

            if next_node not in levels:

                levels[next_node] = current_level + 1

                queue.append(next_node)

    # -------------------------------------------------
    # Элементы, до которых BFS не дошёл
    # -------------------------------------------------

    for node in process.nodes:

        if node.id not in levels:
            levels[node.id] = 0

    # -------------------------------------------------
    # Группируем элементы по уровням
    # -------------------------------------------------

    level_nodes = {}

    for node in process.nodes:

        level = levels[node.id]

        if level not in level_nodes:
            level_nodes[level] = []

        level_nodes[level].append(node)

    # -------------------------------------------------
    # Рассчитываем координаты
    # -------------------------------------------------

    for level, nodes in level_nodes.items():

        x = start_x + level * horizontal_gap

        total_height = (
            len(nodes) * 80
            + (len(nodes) - 1) * vertical_gap
        )

        y = start_y - total_height / 2

        for node in nodes:

            if node.type in ("start_event", "end_event"):

                width = 36
                height = 36

            elif node.type == "exclusive_gateway":

                width = 50
                height = 50

            else:

                width = 120
                height = 80

            positions[node.id] = {
                "x": x,
                "y": y,
                "width": width,
                "height": height
            }

            y += height + vertical_gap

    return positions


def generate_bpmn_xml(process: BPMNProcess) -> str:

    # =====================================================
    # 1. DEFINITIONS
    # =====================================================

    definitions = ET.Element(
        f"{{{BPMN_NS}}}definitions",
        {
            "id": "Definitions_1",
            "targetNamespace": "http://example.com/bpmn"
        }
    )

    # =====================================================
    # 2. PROCESS
    # =====================================================

    bpmn_process = ET.SubElement(
        definitions,
        f"{{{BPMN_NS}}}process",
        {
            "id": "Process_1",
            "name": process.process_name,
            "isExecutable": "false"
        }
    )

    # =====================================================
    # 3. СОЗДАЁМ НОРМАЛЬНЫЕ BPMN ID
    # =====================================================

    # Здесь:
    #
    # ID от GigaChat:
    #     1
    #     2
    #     3
    #
    # превращаются в:
    #     StartEvent_1
    #     Task_1
    #     Gateway_1
    #
    # Это позволяет не зависеть от того,
    # какие ID придумала модель.

    bpmn_ids = {}

    counters = {
        "start_event": 0,
        "end_event": 0,
        "task": 0,
        "exclusive_gateway": 0
    }

    for node in process.nodes:

        counters[node.type] += 1

        if node.type == "start_event":

            bpmn_id = f"StartEvent_{counters[node.type]}"
            element_type = "startEvent"

        elif node.type == "end_event":

            bpmn_id = f"EndEvent_{counters[node.type]}"
            element_type = "endEvent"

        elif node.type == "task":

            bpmn_id = f"Task_{counters[node.type]}"
            element_type = "task"

        elif node.type == "exclusive_gateway":

            bpmn_id = f"Gateway_{counters[node.type]}"
            element_type = "exclusiveGateway"

        else:

            raise ValueError(
                f"Неизвестный тип BPMN элемента: {node.type}"
            )

        bpmn_ids[node.id] = bpmn_id

        ET.SubElement(
            bpmn_process,
            f"{{{BPMN_NS}}}{element_type}",
            {
                "id": bpmn_id,
                "name": node.name
            }
        )

    # =====================================================
    # 4. SEQUENCE FLOWS
    # =====================================================

    for index, edge in enumerate(process.edges):

        flow_id = f"Flow_{index + 1}"

        # Проверяем существование source
        if edge.source not in bpmn_ids:

            raise ValueError(
                f"Источник связи не найден: {edge.source}"
            )

        # Проверяем существование target
        if edge.target not in bpmn_ids:

            raise ValueError(
                f"Цель связи не найдена: {edge.target}"
            )

        source_ref = bpmn_ids[edge.source]
        target_ref = bpmn_ids[edge.target]

        flow_attributes = {
            "id": flow_id,
            "sourceRef": source_ref,
            "targetRef": target_ref
        }

        if edge.condition:
            flow_attributes["name"] = edge.condition

        ET.SubElement(
            bpmn_process,
            f"{{{BPMN_NS}}}sequenceFlow",
            flow_attributes
        )

    # =====================================================
    # 5. BPMN DIAGRAM
    # =====================================================

    diagram = ET.SubElement(
        definitions,
        f"{{{BPMNDI_NS}}}BPMNDiagram",
        {
            "id": "BPMNDiagram_1"
        }
    )

    plane = ET.SubElement(
        diagram,
        f"{{{BPMNDI_NS}}}BPMNPlane",
        {
            "id": "BPMNPlane_1",
            "bpmnElement": "Process_1"
        }
    )

    # =====================================================
    # 6. ПОЗИЦИИ
    # =====================================================

    positions = calculate_positions(process)

    # =====================================================
    # 7. BPMN SHAPES
    # =====================================================

    for node in process.nodes:

        position = positions[node.id]

        bpmn_id = bpmn_ids[node.id]

        shape = ET.SubElement(
            plane,
            f"{{{BPMNDI_NS}}}BPMNShape",
            {
                "id": f"{bpmn_id}_di",
                "bpmnElement": bpmn_id
            }
        )

        ET.SubElement(
            shape,
            f"{{{DC_NS}}}Bounds",
            {
                "x": str(position["x"]),
                "y": str(position["y"]),
                "width": str(position["width"]),
                "height": str(position["height"])
            }
        )

    # =====================================================
    # 8. BPMN EDGES
    # =====================================================

    for index, edge in enumerate(process.edges):

        source = positions[edge.source]
        target = positions[edge.target]

        flow_id = f"Flow_{index + 1}"

        edge_element = ET.SubElement(
            plane,
            f"{{{BPMNDI_NS}}}BPMNEdge",
            {
                "id": f"{flow_id}_di",
                "bpmnElement": flow_id
            }
        )

        # -------------------------------------------------
        # Определяем точки соединения
        # -------------------------------------------------

        source_x = source["x"] + source["width"]
        source_y = source["y"] + source["height"] / 2

        target_x = target["x"]
        target_y = target["y"] + target["height"] / 2

        # -------------------------------------------------
        # Начальная точка
        # -------------------------------------------------

        ET.SubElement(
            edge_element,
            f"{{{DI_NS}}}waypoint",
            {
                "x": str(source_x),
                "y": str(source_y)
            }
        )

        # -------------------------------------------------
        # Конечная точка
        # -------------------------------------------------

        ET.SubElement(
            edge_element,
            f"{{{DI_NS}}}waypoint",
            {
                "x": str(target_x),
                "y": str(target_y)
            }
        )

    # =====================================================
    # 9. ФОРМАТИРУЕМ XML
    # =====================================================

    xml_string = ET.tostring(
        definitions,
        encoding="unicode"
    )

    pretty_xml = minidom.parseString(
        xml_string
    ).toprettyxml(
        indent="    "
    )

    return pretty_xml
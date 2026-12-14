from app.bpmn.schema import BPMNProcess
from app.bpmn.example import example_process


def test_example_process_is_valid():
    process = BPMNProcess(
        **example_process
    )

    assert process.process_name
    assert len(process.nodes) > 0
    assert len(process.edges) > 0


def test_example_process_json():
    process = BPMNProcess(
        **example_process
    )

    json_data = process.model_dump_json(
        indent=2
    )

    assert json_data
    assert "process_name" in json_data
    assert "nodes" in json_data
    assert "edges" in json_data
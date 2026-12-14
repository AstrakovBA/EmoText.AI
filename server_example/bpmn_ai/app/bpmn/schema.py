from pydantic import BaseModel, Field
from typing import List, Optional


class Node(BaseModel):
    """
    Один элемент BPMN-диаграммы.
    """

    id: str = Field(..., description="Уникальный идентификатор элемента")
    type: str = Field(
        ...,
        description="Тип элемента BPMN: start_event, end_event, task, exclusive_gateway"
    )
    name: str = Field(..., description="Название элемента")


class Edge(BaseModel):
    """
    Связь между двумя элементами BPMN.
    """

    source: str = Field(..., description="ID исходного элемента")
    target: str = Field(..., description="ID целевого элемента")

    condition: Optional[str] = Field(
        None,
        description="Условие перехода, например Да или Нет"
    )


class BPMNProcess(BaseModel):
    """
    Полное описание бизнес-процесса.
    """

    process_name: str = Field(..., description="Название процесса")

    nodes: List[Node] = Field(
        ...,
        description="Список элементов процесса"
    )

    edges: List[Edge] = Field(
        ...,
        description="Связи между элементами"
    )

class BPMNCheckResult(BaseModel):
    valid: bool
    errors: List[str] = Field(
        default_factory=list,
        description="Критические ошибки BPMN-модели"
    )
    warnings: List[str] = Field(
        default_factory=list,
        description="Предупреждения"
    )
    suggestions: List[str] = Field(
        default_factory=list,
        description="Рекомендации по улучшению"
    )
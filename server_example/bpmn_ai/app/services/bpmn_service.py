import json
import re

from app.bpmn.schema import BPMNProcess, BPMNCheckResult
from app.llm.gigachat import GigaChatProvider
from app.llm.prompts import (
    BPMN_GENERATION_PROMPT,
    BPMN_CHECK_PROMPT,
    BPMN_FIX_PROMPT
)


class BPMNService:
    """
    Сервис генерации и проверки BPMN-процессов через LLM.
    """

    def __init__(self):
        self.llm = GigaChatProvider()

    # =========================================================
    # GENERATE BPMN
    # =========================================================

    def generate_process(
        self,
        process_description: str
    ) -> BPMNProcess:

        prompt = BPMN_GENERATION_PROMPT.format(
            process_description=process_description
        )

        llm_response = self.llm.generate(prompt)

        json_text = self._extract_json(llm_response)

        try:
            process_data = json.loads(json_text)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"GigaChat вернул некорректный JSON: {error}"
            )

        try:
            process = BPMNProcess(**process_data)

        except Exception as error:
            raise ValueError(
                f"JSON не соответствует BPMN-схеме: {error}"
            )

        return process

    # =========================================================
    # EXTRACT JSON
    # =========================================================

    @staticmethod
    def _extract_json(response: str) -> str:
        """
        Извлекает JSON из ответа модели.
        На случай, если модель всё-таки добавила ```json.
        """

        response = response.strip()

        markdown_match = re.search(
            r"```json\s*(.*?)\s*```",
            response,
            re.DOTALL | re.IGNORECASE
        )

        if markdown_match:
            return markdown_match.group(1).strip()

        return response

    # =========================================================
    # CHECK BPMN
    # =========================================================

    def check_process(
        self,
        bpmn_xml: str,
        process_description: str
    ) -> BPMNCheckResult:

        prompt = BPMN_CHECK_PROMPT.format(
            bpmn_xml=bpmn_xml,
            process_description=process_description
        )

        llm_response = self.llm.generate(prompt)

        json_text = self._extract_json(llm_response)

        try:
            result_data = json.loads(json_text)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"GigaChat вернул некорректный JSON "
                f"при проверке BPMN: {error}"
            )

        try:
            result = BPMNCheckResult(**result_data)

        except Exception as error:
            raise ValueError(
                f"Результат проверки не соответствует схеме: {error}"
            )

        return result

    # =========================================================
    # FIX BPMN
    # =========================================================

    def fix_process(
        self,
        bpmn_xml: str,
        check_result: BPMNCheckResult
    ) -> str:

        prompt = BPMN_FIX_PROMPT.format(
            check_result=check_result.model_dump_json(
                ensure_ascii=False,
                indent=2
            ),
            bpmn_xml=bpmn_xml
        )

        llm_response = self.llm.generate(prompt)

        fixed_xml = self._extract_xml(llm_response)

        if not fixed_xml:
            raise ValueError(
                "GigaChat не вернул исправленную BPMN-модель."
            )

        if "<bpmn:definitions" not in fixed_xml:
            raise ValueError(
                "GigaChat вернул некорректный BPMN XML."
            )

        return fixed_xml

    # =========================================================
    # EXTRACT XML
    # =========================================================

    @staticmethod
    def _extract_xml(response: str) -> str:
        response = response.strip()

        markdown_match = re.search(
            r"```(?:xml)?\s*(.*?)\s*```",
            response,
            re.DOTALL | re.IGNORECASE
        )

        if markdown_match:
            response = markdown_match.group(1).strip()

        start = response.find(
            "<?xml"
        )

        if start == -1:
            start = response.find(
                "<bpmn:definitions"
            )

        if start == -1:
            return ""

        return response[start:].strip()
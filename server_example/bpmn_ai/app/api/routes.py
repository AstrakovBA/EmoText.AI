from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from app.bpmn.schema import BPMNCheckResult
from app.bpmn.generator import generate_bpmn_xml
from app.services.bpmn_service import BPMNService


router = APIRouter()

templates = Jinja2Templates(
    directory="templates"
)

bpmn_service = BPMNService()


class BPMNGenerateRequest(BaseModel):
    description: str


class BPMNCheckRequest(BaseModel):
    bpmn_xml: str
    process_description: str

class BPMNFixRequest(BaseModel):
    bpmn_xml: str
    check_result: dict

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html"
    )


@router.post("/api/bpmn/generate")
async def generate_bpmn(request: BPMNGenerateRequest):
    try:
        process = bpmn_service.generate_process(
            request.description
        )

        xml = generate_bpmn_xml(process)

        return Response(
            content=xml,
            media_type="application/xml"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(
            f"Ошибка генерации BPMN: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Не удалось обратиться к GigaChat. "
                "Попробуйте ещё раз."
            )
        )


@router.post("/api/bpmn/check")
async def check_bpmn(request: BPMNCheckRequest):
    try:
        result = bpmn_service.check_process(
            request.bpmn_xml,
            request.process_description
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(
            f"Ошибка проверки BPMN: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Не удалось проверить BPMN "
                "через GigaChat."
            )
        )

@router.post("/api/bpmn/fix")
async def fix_bpmn(request: BPMNFixRequest):
    try:
        check_result = BPMNCheckResult(
            **request.check_result
        )

        xml = bpmn_service.fix_process(
            request.bpmn_xml,
            check_result
        )

        return Response(
            content=xml,
            media_type="application/xml"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(
            f"Ошибка автоматического исправления BPMN: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Не удалось автоматически "
                "исправить BPMN через GigaChat."
            )
        )
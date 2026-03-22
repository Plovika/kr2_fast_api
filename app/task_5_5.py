import re
from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, ValidationError, field_validator

router = APIRouter()

accept_language_pattern = re.compile(
    r"^[a-zA-Z]{2,3}(?:-[a-zA-Z]{2})?(?:,[a-zA-Z]{2,3}(?:-[a-zA-Z]{2})?(?:;q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?)*$"
)


class CommonHeaders(BaseModel):
    user_agent: str
    accept_language: str

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, value: str):
        if not accept_language_pattern.match(value):
            raise ValueError("Invalid Accept-Language format")
        return value


def get_common_headers(
    user_agent: str = Header(default=None, alias="User-Agent"),
    accept_language: str = Header(default=None, alias="Accept-Language"),
) -> CommonHeaders:
    if not user_agent or not accept_language:
        raise HTTPException(status_code=400, detail="Required headers are missing")

    try:
        return CommonHeaders(
            user_agent=user_agent,
            accept_language=accept_language
        )
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.errors())


@router.get("/headers_common")
def headers_common(headers: CommonHeaders = Depends(get_common_headers)):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }


@router.get("/info")
def info(response: Response, headers: CommonHeaders = Depends(get_common_headers)):
    response.headers["X-Server-Time"] = datetime.now().isoformat(timespec="seconds")
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }
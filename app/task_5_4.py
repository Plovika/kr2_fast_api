import re

from fastapi import APIRouter, HTTPException, Header

router = APIRouter()

accept_language_pattern = re.compile(
    r"^[a-zA-Z]{2,3}(?:-[a-zA-Z]{2})?(?:,[a-zA-Z]{2,3}(?:-[a-zA-Z]{2})?(?:;q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?)*$"
)


@router.get("/headers")
def get_headers(
    user_agent: str = Header(default=None, alias="User-Agent"),
    accept_language: str = Header(default=None, alias="Accept-Language"),
):
    if not user_agent or not accept_language:
        raise HTTPException(status_code=400, detail="Required headers are missing")

    if not accept_language_pattern.match(accept_language):
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")

    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }
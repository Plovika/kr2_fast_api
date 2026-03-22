import uuid

from fastapi import APIRouter, HTTPException, Request, Response

router = APIRouter()

users_db = {
    "user123": {
        "password": "password123",
        "profile": {
            "username": "user123",
            "email": "user123@example.com"
        }
    }
}

sessions = {}


async def get_credentials(request: Request):
    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type:
        data = await request.json()
        return data.get("username"), data.get("password")

    form = await request.form()
    return form.get("username"), form.get("password")


@router.post("/login")
async def login(request: Request, response: Response):
    username, password = await get_credentials(request)

    if username not in users_db or users_db[username]["password"] != password:
        raise HTTPException(status_code=401, detail="Unauthorized")

    session_token = str(uuid.uuid4())
    sessions[session_token] = username

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True
    )

    return {"message": "Login successful"}


@router.get("/user")
def get_user(request: Request, response: Response):
    session_token = request.cookies.get("session_token")

    if not session_token or session_token not in sessions:
        response.status_code = 401
        return {"message": "Unauthorized"}

    username = sessions[session_token]
    return users_db[username]["profile"]
import uuid

from fastapi import APIRouter, HTTPException, Request, Response
from itsdangerous import BadSignature, Signer

router = APIRouter()

SECRET_KEY = "secret-key-for-task-5-2"
signer = Signer(SECRET_KEY)

users_db = {
    "user123": {
        "password": "password123",
        "profile": {
            "username": "user123",
            "email": "user123@example.com"
        }
    }
}

signed_sessions = {}


async def get_credentials(request: Request):
    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type:
        data = await request.json()
        return data.get("username"), data.get("password")

    form = await request.form()
    return form.get("username"), form.get("password")


@router.post("/login_signed")
async def login_signed(request: Request, response: Response):
    username, password = await get_credentials(request)

    if username not in users_db or users_db[username]["password"] != password:
        raise HTTPException(status_code=401, detail="Unauthorized")

    user_id = str(uuid.uuid4())
    token = signer.sign(user_id.encode()).decode()
    signed_sessions[user_id] = username

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=300
    )

    return {"message": "Login successful", "user_id": user_id}


@router.get("/profile_signed")
def profile_signed(request: Request, response: Response):
    token = request.cookies.get("session_token")

    if not token:
        response.status_code = 401
        return {"message": "Unauthorized"}

    try:
        user_id = signer.unsign(token.encode()).decode()
    except BadSignature:
        response.status_code = 401
        return {"message": "Unauthorized"}

    if user_id not in signed_sessions:
        response.status_code = 401
        return {"message": "Unauthorized"}

    username = signed_sessions[user_id]
    return users_db[username]["profile"]
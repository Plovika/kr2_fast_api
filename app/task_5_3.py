import time
import uuid

from fastapi import APIRouter, Request, Response
from itsdangerous import BadSignature, Signer

router = APIRouter()

SECRET_KEY = "secret-key-for-task-5-3"
signer = Signer(SECRET_KEY)

SESSION_MAX_AGE = 300
SESSION_REFRESH_AFTER = 180

users_db = {
    "user123": {
        "password": "password123",
        "profile": {
            "username": "user123",
            "email": "user123@example.com"
        }
    }
}

user_sessions = {}


async def get_credentials(request: Request):
    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type:
        data = await request.json()
        return data.get("username"), data.get("password")

    form = await request.form()
    return form.get("username"), form.get("password")


def make_token(user_id: str, last_activity: int) -> str:
    value = f"{user_id}.{last_activity}"
    return signer.sign(value.encode()).decode()


def parse_token(token: str):
    unsigned = signer.unsign(token.encode()).decode()
    user_id, timestamp = unsigned.rsplit(".", 1)
    return user_id, int(timestamp)


@router.post("/login_dynamic")
async def login_dynamic(request: Request, response: Response):
    username, password = await get_credentials(request)

    if username not in users_db or users_db[username]["password"] != password:
        response.status_code = 401
        return {"message": "Unauthorized"}

    user_id = str(uuid.uuid4())
    now = int(time.time())
    token = make_token(user_id, now)
    user_sessions[user_id] = username

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False,
        max_age=300
    )

    return {"message": "Login successful"}


@router.get("/profile_dynamic")
def profile_dynamic(request: Request, response: Response):
    token = request.cookies.get("session_token")

    if not token:
        response.status_code = 401
        return {"message": "Session expired"}

    try:
        user_id, last_activity = parse_token(token)
    except BadSignature:
        response.status_code = 401
        return {"message": "Invalid session"}
    except Exception:
        response.status_code = 401
        return {"message": "Invalid session"}

    if user_id not in user_sessions:
        response.status_code = 401
        return {"message": "Invalid session"}

    now = int(time.time())
    elapsed = now - last_activity

    if elapsed >= SESSION_MAX_AGE:
        response.status_code = 401
        return {"message": "Session expired"}

    if SESSION_REFRESH_AFTER <= elapsed < SESSION_MAX_AGE:
        new_token = make_token(user_id, now)
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=False,
            max_age=300
        )

    username = user_sessions[user_id]
    return users_db[username]["profile"]
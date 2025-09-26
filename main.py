from fastapi import FastAPI, HTTPException, status, Depends
from uuid import uuid4, UUID
from datetime import datetime
from schemas import UserCreate, UserResponse, Role
from dependencies import get_current_user

app = FastAPI()
users_db = []

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate):
    if any(u["username"] == data.username for u in users_db):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Username sudah ada")
    if any(u["email"] == data.email for u in users_db):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Email sudah ada")

    new_user = {
        "id": uuid4(),
        "username": data.username,
        "email": data.email,
        "password": data.password,
        "role": data.role,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    users_db.append(new_user)
    return new_user

@app.get("/users", response_model=list[UserResponse])
def read_all_users(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != Role.admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Hanya admin yang boleh")
    return users_db

@app.get("/users/{user_id}", response_model=UserResponse)
def read_user(user_id: UUID, current_user: dict = Depends(get_current_user)):
    user = next((u for u in users_db if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User tidak ditemukan")
    if current_user["role"] != Role.admin and current_user["id"] != user_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Tidak boleh lihat user lain")
    return user

@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: UUID, data: UserCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != Role.admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Hanya admin")
    user = next((u for u in users_db if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User tidak ditemukan")
    user.update({
        "username": data.username,
        "email": data.email,
        "password": data.password,
        "role": data.role,
        "updated_at": datetime.utcnow(),
    })
    return user

@app.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: UUID, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != Role.admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Hanya admin")
    idx = next((i for i, u in enumerate(users_db) if u["id"] == user_id), None)
    if idx is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User tidak ditemukan")
    users_db.pop(idx)
    return {"detail": "User dihapus"}

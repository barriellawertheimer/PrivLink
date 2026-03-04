from pydantic import BaseModel
import os

class Settings(BaseModel):
    base_url: str = os.getenv("BASE_URL", "http://localhost:8080")
    admin_token: str = os.getenv("ADMIN_TOKEN", "changeme")
    db_path: str = os.getenv("DB_PATH", "/data/privlink.db")

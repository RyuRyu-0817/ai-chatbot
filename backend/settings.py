from __future__ import annotations
from pathlib import Path
from typing import ClassVar
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # /backendをbase_url
    BASE_DIR: ClassVar[Path] = Path(__file__).resolve().parents[1] / "backend"

    # .envから設定を読み込む
    model_config = SettingsConfigDict(env_file=f"{BASE_DIR}/.env", extra="ignore")

    # DB系
    DB_PATH: Path = BASE_DIR / "data" / "db.sqlite3"
    DB_URL: str = ""    
    CHROMA_PATH: Path = BASE_DIR / "data" / "chroma"    

    # LLM系
    OLLAMA_BASE_URL: str
    TEXT_MODEL: str
    CODE_MODEL: str
    EMBED_MODEL: str
    
    # Token系
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    # Document系
    DOCUMENT_PATH: str

    # ====== 生成後フック：依存値の補完やディレクトリ作成 ======
    def model_post_init(self, __context) -> None:
        # DB_URL が未指定なら DB_PATH から作る
        if not self.DB_URL:
            self.DB_URL = f"sqlite:///{self.DB_PATH}"

        # 親ディレクトリを必ず作成（SQLiteの "unable to open database file" 対策）
        Path(self.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
        Path(self.CHROMA_PATH).mkdir(parents=True, exist_ok=True)

settings = Settings()
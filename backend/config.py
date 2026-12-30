from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file = ".env",
        extra = "ignore",
    )
    #Load matching env vars, defaults to "" 
    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = ""

    openai_timeout: float = 30.0
    openai_max_output_tokens: int = 200
    openai_max_retries: int = 0

    def get_api_key(self) -> str:
        key = self.openai_api_key.get_secret_value().strip()

        if not key :
            raise ValueError("A valid API key is required")
        return key
        
settings = Settings()
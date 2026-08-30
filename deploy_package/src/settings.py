import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    openai_api_key: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    chat_deployment: str = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "")
    embedding_deployment: str = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "")
    embedding_dimensions: int = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))

    search_endpoint: str = os.getenv("AZURE_SEARCH_ENDPOINT", "")
    search_key: str = os.getenv("AZURE_SEARCH_KEY", "")
    search_index: str = os.getenv("AZURE_SEARCH_INDEX", "feedback-index")

    eventhub_connection: str = os.getenv("EVENT_HUB_CONNECTION", "")
    eventhub_name: str = os.getenv("EVENT_HUB_NAME", "feedback-events")

    storage_connection: str = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
    raw_container: str = os.getenv("RAW_CONTAINER", "raw-feedback")
    processed_container: str = os.getenv("PROCESSED_CONTAINER", "processed-feedback")

    app_title: str = os.getenv("APP_TITLE", "Real-Time Feedback Intelligence")
    top_k: int = int(os.getenv("TOP_K", "5"))

    def missing_for_rag(self):
        required = {
            "AZURE_OPENAI_ENDPOINT": self.openai_endpoint,
            "AZURE_OPENAI_API_KEY": self.openai_api_key,
            "AZURE_OPENAI_CHAT_DEPLOYMENT": self.chat_deployment,
            "AZURE_OPENAI_EMBEDDING_DEPLOYMENT": self.embedding_deployment,
            "AZURE_SEARCH_ENDPOINT": self.search_endpoint,
            "AZURE_SEARCH_KEY": self.search_key,
        }
        return [name for name, value in required.items() if not value]

settings = Settings()

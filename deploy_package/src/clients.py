from functools import lru_cache

from openai import OpenAI
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

from .settings import settings


@lru_cache(maxsize=1)
def get_openai_client() -> OpenAI:
    """
    Create and cache the Azure OpenAI client.

    max_retries helps handle temporary Azure OpenAI errors such as
    HTTP 429 rate-limit responses.

    timeout prevents requests from waiting indefinitely.
    """
    return OpenAI(
        base_url=f"{settings.openai_endpoint.rstrip('/')}/openai/v1/",
        api_key=settings.openai_api_key,
        max_retries=5,
        timeout=60.0,
    )


@lru_cache(maxsize=1)
def get_search_client() -> SearchClient:
    """
    Create and cache the Azure AI Search client.
    """
    return SearchClient(
        endpoint=settings.search_endpoint,
        index_name=settings.search_index,
        credential=AzureKeyCredential(settings.search_key),
    )
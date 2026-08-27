import os
from dotenv import load_dotenv

from azure.core.credentials import AzureKeyCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SimpleField,
    VectorSearch,
    VectorSearchProfile,
)

load_dotenv()

endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
key = os.environ["AZURE_SEARCH_KEY"]
index_name = os.getenv("AZURE_SEARCH_INDEX", "feedback-index")
dimensions = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))

index_client = SearchIndexClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(key),
)

fields = [
    SimpleField(name="id", type=SearchFieldDataType.String, key=True),
    SearchField(name="title", type=SearchFieldDataType.String, searchable=True),
    SearchField(name="content", type=SearchFieldDataType.String, searchable=True),
    SimpleField(name="rating", type=SearchFieldDataType.Double, filterable=True, sortable=True),
    SearchField(name="sentiment", type=SearchFieldDataType.String, searchable=True, filterable=True),
    SearchField(name="topic", type=SearchFieldDataType.String, searchable=True, filterable=True),
    SimpleField(name="product_id", type=SearchFieldDataType.String, filterable=True),
    SimpleField(
        name="timestamp",
        type=SearchFieldDataType.DateTimeOffset,
        filterable=True,
        sortable=True,
    ),
    SearchField(
        name="content_vector",
        type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
        searchable=True,
        vector_search_dimensions=dimensions,
        vector_search_profile_name="feedback-vector-profile",
    ),
]

vector_search = VectorSearch(
    algorithms=[
        HnswAlgorithmConfiguration(name="feedback-hnsw")
    ],
    profiles=[
        VectorSearchProfile(
            name="feedback-vector-profile",
            algorithm_configuration_name="feedback-hnsw",
        )
    ],
)

index = SearchIndex(
    name=index_name,
    fields=fields,
    vector_search=vector_search,
)

result = index_client.create_or_update_index(index)
print(f"Search index ready: {result.name}")

from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.foundation_models.utils.enums import ModelTypes, DecodingMethods
from langchain_ibm import WatsonxLLM, WatsonxEmbeddings
from config import (
    WATSONX_API_KEY, WATSONX_PROJECT_ID, WATSONX_URL,
    WATSONX_MODEL_ID, WATSONX_EMBED_MODEL_ID, MAX_TOKENS, TEMPERATURE
)


def get_credentials() -> Credentials:
    return Credentials(url=WATSONX_URL, api_key=WATSONX_API_KEY)


def get_llm(temperature: float = TEMPERATURE, max_tokens: int = MAX_TOKENS) -> WatsonxLLM:
    """Return IBM watsonx LLM (Granite) via LangChain wrapper."""
    parameters = {
        "decoding_method": "greedy",
        "max_new_tokens": max_tokens,
        "min_new_tokens": 1,
        "temperature": temperature,
        "repetition_penalty": 1.1,
    }
    return WatsonxLLM(
        model_id=WATSONX_MODEL_ID,
        url=WATSONX_URL,
        apikey=WATSONX_API_KEY,
        project_id=WATSONX_PROJECT_ID,
        params=parameters,
    )


def get_embeddings() -> WatsonxEmbeddings:
    """Return IBM watsonx embeddings model (Slate)."""
    return WatsonxEmbeddings(
        model_id=WATSONX_EMBED_MODEL_ID,
        url=WATSONX_URL,
        apikey=WATSONX_API_KEY,
        project_id=WATSONX_PROJECT_ID,
    )

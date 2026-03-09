import os
from typing import List, Dict, Optional
from abc import abstractmethod

class Tool:
    @property
    @abstractmethod
    def name(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def description(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def parameters(self) -> Dict:
        raise NotImplementedError

    @abstractmethod
    async def run(self, **kwargs) -> str:
        raise NotImplementedError

class ModelException(Exception):
    pass

class ModelLLMProvider:
    async def generate_response(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, **kwargs) -> str:
        raise NotImplementedError

class ModelEmbeddingProvider:
    async def generate_embeddings(self, text: str) -> List[float]:
        raise NotImplementedError

class ModelManager:
    def __init__(self, llm_providers: Dict[str, ModelLLMProvider], embedding_providers: Dict[str, ModelEmbeddingProvider]):
        for name, provider in llm_providers.items():
            if not isinstance(provider, ModelLLMProvider):
                raise ModelException(f"Provider {name} must be an instance of ModelLLMProvider")

        for name, provider in embedding_providers.items():
            if not isinstance(provider, ModelEmbeddingProvider):
                raise ModelException(f"Provider {name} must be an instance of ModelEmbeddingProvider")

        self.llm_providers = llm_providers
        self.embedding_providers = embedding_providers
        # Separate providers for LLM and Embeddings
        self.default_llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", os.getenv("DEFAULT_AI_PROVIDER", "ollama"))
        self.default_embedding_provider = os.getenv("DEFAULT_EMBEDDING_PROVIDER", "ollama")
        
        self.current_llm_provider = self.default_llm_provider
        self.current_embedding_provider = self.default_embedding_provider

    def set_llm_provider(self, name: str):
        if name in self.llm_providers:
            self.current_llm_provider = name
            return True
        return False

    def set_embedding_provider(self, name: str):
        if name in self.embedding_providers:
            self.current_embedding_provider = name
            return True
        return False

    async def chat(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, provider: Optional[str] = None) -> str:
        p_name = provider or self.current_llm_provider
        provider_instance = self.llm_providers.get(p_name)
        if not provider_instance:
            raise ModelException(f"Provider {p_name} not found.")
        
        return await provider_instance.generate_response(messages, tools=tools)

    async def embed(self, text: str, provider: Optional[str] = None) -> List[float]:
        p_name = provider or self.current_embedding_provider
        provider_instance = self.embedding_providers.get(p_name)
        if not provider_instance:
            raise ModelException(f"Provider {p_name} not found.")
        
        return await provider_instance.generate_embeddings(text)

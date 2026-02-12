from dataclasses import dataclass
from pathlib import Path
import os


@dataclass
class FoundryConfig:
    endpoint: str
    api_key: str
    model: str
    temperature: float = 0.7
    max_output_tokens: int = 512
    use_default_credential: bool = False
    scope: str = "https://cognitiveservices.azure.com/.default"


@dataclass
class ProjectConfig:
    foundry: FoundryConfig
    data_dir: Path
    drafts_dir: Path

    @staticmethod
    def load() -> "ProjectConfig":
        base = Path(__file__).resolve().parent.parent
        data_dir = base / "data"
        drafts_dir = base / "drafts"
        drafts_dir.mkdir(parents=True, exist_ok=True)

        endpoint = os.getenv("FOUNDRY_ENDPOINT", "http://localhost:8000")
        api_key = os.getenv("FOUNDRY_API_KEY", "changeme")
        model = os.getenv("FOUNDRY_MODEL", "gpt-5.1-reasoning")
        temperature = float(os.getenv("FOUNDRY_TEMPERATURE", "0.7"))
        max_output_tokens = int(os.getenv("FOUNDRY_MAX_TOKENS", "512"))
        auth_mode = os.getenv("FOUNDRY_AUTH_MODE", "api-key").lower()
        scope = os.getenv("FOUNDRY_SCOPE", "https://cognitiveservices.azure.com/.default")
        use_default_credential = auth_mode in {"default", "msi", "managed"}

        return ProjectConfig(
            foundry=FoundryConfig(
                endpoint=endpoint,
                api_key=api_key,
                model=model,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                use_default_credential=use_default_credential,
                scope=scope,
            ),
            data_dir=data_dir,
            drafts_dir=drafts_dir,
        )

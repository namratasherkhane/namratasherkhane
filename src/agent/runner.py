from pathlib import Path
from typing import List

from src.config import ProjectConfig
from src.foundry_client import FoundryChatClient
from src.grounding.knowledge_base import KnowledgeBase
from src.agent.reasoning import build_messages
from src.tools.drafts import save_draft
from src.tools.mcp_filesystem import FileSystemMCPClient
from src.tools.web_search import search_industry_news


class SocialAgent:
    def __init__(self, cfg: ProjectConfig) -> None:
        self.cfg = cfg
        self.kb = KnowledgeBase(cfg.data_dir)
        self.llm = FoundryChatClient(
            endpoint=cfg.foundry.endpoint,
            api_key=cfg.foundry.api_key,
            model=cfg.foundry.model,
            temperature=cfg.foundry.temperature,
            max_output_tokens=cfg.foundry.max_output_tokens,
            use_default_credential=cfg.foundry.use_default_credential,
            scope=cfg.foundry.scope,
        )

    def _gather_context(self, request: str, include_news: bool) -> List[str]:
        contexts = []
        
        # Search knowledge base with source attribution
        search_results = self.kb.search(request, top_k=4)
        for result in search_results:
            context_line = f"[Source: {result['source']}] {result['content'][:200]}..."
            contexts.append(context_line)
        
        if include_news:
            news = search_industry_news(request)
            news_lines = [f"{item['title']}: {item['snippet']}" for item in news]
            contexts.append("News snippets:\n" + "\n".join(news_lines))
        
        return contexts

    def generate_post(
        self,
        *,
        platform: str,
        request: str,
        include_news: bool = True,
        save: bool = True,
    ) -> str:
        contexts = self._gather_context(request, include_news=include_news)
        messages = build_messages(platform, request, contexts)
        response = self.llm.chat(messages)
        content = response.content

        if save:
            mcp_client = FileSystemMCPClient.from_env()
            if mcp_client:
                path = self.cfg.drafts_dir / "mcp" / f"{platform.lower()}-draft.md"
                mcp_client.write_file(path, content)
                content = f"Draft saved via MCP to {path}\n\n" + content
            else:
                path = save_draft(self.cfg.drafts_dir, platform, content)
                content = f"Draft saved to {path}\n\n" + content
        return content

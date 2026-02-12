# Nimbus BFSI Social Agent (Microsoft Foundry + Python)

AI agent that helps a loan-focused BFSI comms team craft platform-ready social content. It uses Microsoft Foundry for reasoning, grounds on brand and industry context, and can be extended with MCP tools for actions like saving drafts or fetching news.

## Milestones
1) Environment
- Deploy a reasoning-capable model (e.g., gpt-5.1-reasoning) in Microsoft Foundry.
- Capture endpoint + API key or enable DefaultAzureCredential access (managed identity/service principal).

2) Agent
- Instructions encode brand, audience, and compliance rules.
- Reasoning patterns: brief chain-of-thought, ReAct flavor prompts, platform style guides.

3) Grounding
- Brand file: data/brand_guidelines.md
- Industry trends: data/industry_trends.csv
- Platform prompts: data/platform_prompts.md
- File Search tool: retrieves documents with source attribution and relevance scoring.
- Knowledge base supports: keyword search, source filtering, document listing.
- Agent references grounded knowledge in responses with [source] citations.

4) Tools (extensible)
- Draft saving (filesystem) via src/tools/drafts.py.
- Placeholder web search tool to swap for MCP/Bing/LinkedIn APIs.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
copy .env.example .env  # fill Foundry endpoint + key + model name
```

## Run the agent (CLI)
```bash
python -m src.main linkedin "Promote festival season loan tips"
```
Flags: `--no-news` to skip news snippets, `--no-save` to avoid writing drafts.

## Adapting to your Foundry instance
- The client prefers `azure-ai-inference` (`FoundryChatClient` in src/foundry_client.py). If that package is unavailable, it falls back to an OpenAI-style HTTP POST at `<endpoint>/chat/completions`. Update the path/headers to match your deployment.
- Set `FOUNDRY_MODEL` to your deployed model ID.
- Authentication: set `FOUNDRY_AUTH_MODE=default` to use `DefaultAzureCredential` (requires managed identity/SP with cognitive scope) or leave unset to use `FOUNDRY_API_KEY`.

## Integrating MCP / external APIs & Tools

**File Search (Grounding):**
- src/tools/file_search.py provides MCP-compatible tool definitions for searching knowledge base.
- The agent automatically grounds responses on brand_guidelines.md and industry_trends.csv.
- Extend by adding more .md files to data/ or .csv files with columns like 'trend', 'insight', 'cta'.
- Example: Query file search to retrieve brand voice guidelines before generating posts.

**File System MCP (Draft saving):**
- Configure env vars: `MCP_FS_URL` and optional `MCP_FS_TOKEN`.
- When set, drafts are saved via MCP using the `write_file` tool; otherwise local disk is used.
- Implementation: src/tools/mcp_filesystem.py and fallback in src/agent/runner.py.

**External APIs:**
- Replace src/tools/web_search.py with an MCP-backed search tool (e.g., Bing or Microsoft Learn MCP server) and pass snippets into the prompt.
- Connect a scheduling API (e.g., LinkedIn) and expose it as a tool the agent can call.


## Folder map & Key Components

**Grounding & Retrieval:**
- src/grounding/knowledge_base.py: Document store with file search, source tracking, relevance scoring
- src/tools/file_search.py: MCP-style file search tool (OpenAI-compatible tool definitions)
- data/: Brand guidelines, industry trends, platform-specific prompts (all indexed for search)


- src/config.py: loads env/config.
- src/foundry_client.py: Foundry chat adapter.
- src/agent/: instructions and message builder.
- src/grounding/: lightweight retriever over brand/trend files.
- src/tools/: draft saver and search placeholder.
- data/: grounding assets (editable).

## Next improvements
- Swap keyword retrieval for embeddings + vector search.
- Add eval scripts with golden Q&A pairs for regression.
- Wire an MCP server for news/knowledge retrieval and a posting API.

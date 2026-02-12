"""MCP-style file search tool for knowledge base retrieval."""
from pathlib import Path
from typing import List, Dict, Any
from src.grounding.knowledge_base import KnowledgeBase


class FileSearchTool:
    """MCP-compatible file search tool for querying knowledge base."""
    
    def __init__(self, data_dir: Path):
        self.kb = KnowledgeBase(data_dir)
    
    def search_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search knowledge base documents.
        
        Args:
            query: Search query string
            top_k: Number of results to return
            
        Returns:
            List of documents with source attribution and relevance score
            
        Example:
            >>> tool = FileSearchTool(data_dir)
            >>> results = tool.search_knowledge_base("festival loans transparency")
            >>> for result in results:
            ...     print(f"{result['source']}: {result['content'][:100]}")
        """
        return self.kb.search(query, top_k=top_k)
    
    def search_by_source(self, source: str) -> List[Dict[str, Any]]:
        """Search documents by source file name.
        
        Args:
            source: Source file pattern (e.g., 'brand_guidelines', 'industry_trends')
            
        Returns:
            List of documents from matching sources
        """
        return self.kb.search_by_source(source)
    
    def list_available_sources(self) -> Dict[str, int]:
        """List all available knowledge base sources.
        
        Returns:
            Dict mapping source names to document counts
            
        Example:
            >>> sources = tool.list_available_sources()
            >>> print(sources)
            {'brand_guidelines.md': 5, 'industry_trends.csv': 4, ...}
        """
        return self.kb.list_sources()
    
    def get_source_content(self, source: str) -> str:
        """Get full content of a specific source.
        
        Args:
            source: Source file name
            
        Returns:
            Full text content of the source file
        """
        for doc in self.kb.documents:
            if source in doc.source:
                return doc.content
        return f"Source '{source}' not found"
    
    def as_mcp_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return OpenAI-compatible tool definitions for use with Foundry.
        
        These can be passed to the chat API as tools parameter.
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "search_knowledge_base",
                    "description": "Search brand guidelines, industry trends, and documentation",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query for knowledge base"
                            },
                            "top_k": {
                                "type": "integer",
                                "description": "Number of results to return (default 3)",
                                "default": 3
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_available_sources",
                    "description": "List all available knowledge base sources and document counts",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            }
        ]

from pathlib import Path
from typing import List, Tuple, Dict, Any
import pandas as pd
import re
from dataclasses import dataclass


@dataclass
class Document:
    """Represents a document with content and source metadata."""
    content: str
    source: str
    doc_type: str  # 'brand', 'trend', 'file'
    score: float = 0.0


class KnowledgeBase:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.brand_path = data_dir / "brand_guidelines.md"
        self.trends_path = data_dir / "industry_trends.csv"
        self.documents: List[Document] = []
        self._load_all_sources()

    def _load_all_sources(self) -> None:
        """Load all data sources into unified document store."""
        self.documents = []
        
        # Load brand guidelines
        self._load_brand_sections()
        
        # Load industry trends
        self._load_trends()
        
        # Load all markdown files in data directory
        self._load_markdown_files()

    def _load_brand_sections(self) -> None:
        """Load brand guidelines as documents."""
        if not self.brand_path.exists():
            return
        raw = self.brand_path.read_text(encoding="utf-8")
        sections = [chunk.strip() for chunk in raw.split("\n## ") if chunk.strip()]
        for i, section in enumerate(sections):
            self.documents.append(
                Document(
                    content=section,
                    source=f"brand_guidelines.md#{i+1}",
                    doc_type="brand"
                )
            )

    def _load_trends(self) -> None:
        """Load industry trends as documents."""
        if not self.trends_path.exists():
            return
        df = pd.read_csv(self.trends_path)
        for idx, row in df.iterrows():
            content = f"Trend: {row['trend']} | Insight: {row['insight']} | CTA: {row['cta']}"
            self.documents.append(
                Document(
                    content=content,
                    source=f"industry_trends.csv#{idx+1}",
                    doc_type="trend"
                )
            )

    def _load_markdown_files(self) -> None:
        """Load all markdown files in data directory."""
        if not self.data_dir.exists():
            return
        for md_file in self.data_dir.glob("*.md"):
            if md_file.name == "brand_guidelines.md":
                continue  # Already loaded
            try:
                content = md_file.read_text(encoding="utf-8")
                self.documents.append(
                    Document(
                        content=content,
                        source=md_file.name,
                        doc_type="file"
                    )
                )
            except Exception:
                pass

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search documents and return results with source attribution.
        
        Args:
            query: Search query string
            top_k: Number of top results to return
            
        Returns:
            List of dicts with 'content', 'source', 'doc_type', and 'score'
        """
        tokens = {t.lower() for t in re.findall(r"\w+", query)}
        
        results: List[Tuple[Document, float]] = []
        for doc in self.documents:
            score = sum(1 for t in tokens if t in doc.content.lower())
            if score > 0:
                doc.score = float(score)
                results.append((doc, score))
        
        # Sort by score descending
        results.sort(key=lambda pair: pair[1], reverse=True)
        
        # Return top_k as dicts with source info
        return [
            {
                "content": doc.content,
                "source": doc.source,
                "doc_type": doc.doc_type,
                "score": score
            }
            for doc, score in results[:top_k]
        ]

    def search_by_source(self, source_pattern: str) -> List[Dict[str, Any]]:
        """Search documents by source file pattern.
        
        Args:
            source_pattern: Pattern to match in source (e.g., 'brand_guidelines', 'trends')
            
        Returns:
            List of matching documents
        """
        pattern = source_pattern.lower()
        return [
            {
                "content": doc.content,
                "source": doc.source,
                "doc_type": doc.doc_type,
            }
            for doc in self.documents
            if pattern in doc.source.lower()
        ]

    def list_sources(self) -> Dict[str, int]:
        """List all available sources and document counts."""
        sources: Dict[str, int] = {}
        for doc in self.documents:
            sources[doc.source] = sources.get(doc.source, 0) + 1
        return sources


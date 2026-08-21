"""
Data models for news article content and metadata.
"""
from dataclasses import dataclass, field
from typing import List, Optional
import json


@dataclass
class Article:
    """Represents a fully extracted news article."""
    url: str
    title: str
    content: str
    paragraphs: List[str] = field(default_factory=list)
    author: Optional[str] = None
    published_date: Optional[str] = None
    summary: Optional[str] = None
    top_image: Optional[str] = None
    site_name: Optional[str] = None
    word_count: int = 0

    def __post_init__(self):
        if not self.word_count and self.content:
            self.word_count = len(self.content.split())

    def to_dict(self) -> dict:
        """Converts article instance to dictionary."""
        return {
            "url": self.url,
            "title": self.title,
            "author": self.author,
            "published_date": self.published_date,
            "summary": self.summary,
            "site_name": self.site_name,
            "top_image": self.top_image,
            "word_count": self.word_count,
            "paragraphs_count": len(self.paragraphs),
            "paragraphs": self.paragraphs,
            "content": self.content,
        }

    def to_json(self, indent: int = 2) -> str:
        """Converts article to structured JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def to_markdown(self) -> str:
        """Formats the article as readable Markdown."""
        lines = []
        lines.append(f"# {self.title}\n")
        
        meta = []
        if self.author:
            meta.append(f"**Autor:** {self.author}")
        if self.published_date:
            meta.append(f"**Fecha:** {self.published_date}")
        if self.site_name:
            meta.append(f"**Fuente:** {self.site_name}")
        if meta:
            lines.append(" | ".join(meta) + "\n")
            
        if self.url:
            lines.append(f"**Enlace original:** [{self.url}]({self.url})\n")

        if self.top_image:
            lines.append(f"![Imagen del artículo]({self.top_image})\n")

        if self.summary:
            lines.append(f"> **Resumen:** {self.summary}\n")

        lines.append("---\n")

        if self.paragraphs:
            for p in self.paragraphs:
                lines.append(f"{p}\n")
        elif self.content:
            lines.append(f"{self.content}\n")

        return "\n".join(lines)

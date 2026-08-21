"""
Terminal visualizer and file exporter for scraped news articles.
"""
import sys
import os
import textwrap
from typing import Optional
from .models import Article


class Colors:
    """ANSI color codes for terminal formatting."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    
    CYAN = "\033[36m"
    BLUE = "\033[34m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    MAGENTA = "\033[35m"
    WHITE = "\033[37m"


class ArticleFormatter:
    """Formats news articles for terminal display and file exports."""

    def __init__(self, use_color: bool = True, width: int = 80):
        self.use_color = use_color and sys.stdout.isatty()
        self.width = width

    def _c(self, text: str, style: str) -> str:
        if not self.use_color:
            return text
        return f"{style}{text}{Colors.RESET}"

    def format_terminal(self, article: Article) -> str:
        """Formats the article with clean headers and paragraph spacing for terminal."""
        lines = []
        divider = "=" * self.width

        # Header Box
        lines.append(self._c(divider, Colors.CYAN))
        lines.append(self._c(f" 📰 {article.title.upper()}", Colors.BOLD + Colors.WHITE))
        
        meta = []
        if article.author:
            meta.append(f"✍️  {article.author}")
        if article.published_date:
            meta.append(f"📅 {article.published_date}")
        if article.site_name:
            meta.append(f"🏛️  {article.site_name}")
        if article.word_count:
            meta.append(f"📊 {article.word_count} palabras")

        if meta:
            lines.append(" " + self._c(" | ".join(meta), Colors.DIM + Colors.YELLOW))

        if article.url:
            lines.append(f" {self._c('🔗 ' + article.url, Colors.BLUE + Colors.UNDERLINE)}")

        lines.append(self._c(divider, Colors.CYAN))

        # Summary
        if article.summary:
            wrapped_summary = textwrap.fill(
                f"💡 Resumen: {article.summary}",
                width=self.width - 2,
                initial_indent=" ",
                subsequent_indent=" "
            )
            lines.append(self._c(wrapped_summary, Colors.DIM + Colors.CYAN))
            lines.append(self._c("-" * self.width, Colors.DIM))

        # Body Paragraphs
        lines.append("")
        if article.paragraphs:
            for p in article.paragraphs:
                wrapped = textwrap.fill(p, width=self.width - 2, initial_indent=" ", subsequent_indent=" ")
                lines.append(wrapped)
                lines.append("")  # Empty line between paragraphs
        elif article.content:
            lines.append(textwrap.fill(article.content, width=self.width - 2, initial_indent=" ", subsequent_indent=" "))

        lines.append(self._c(divider, Colors.CYAN))
        return "\n".join(lines)

    @staticmethod
    def save_markdown(article: Article, filepath: str) -> str:
        """Saves the article as a Markdown file."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(article.to_markdown())
        return os.path.abspath(filepath)

    @staticmethod
    def save_json(article: Article, filepath: str) -> str:
        """Saves the article as a structured JSON file."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(article.to_json(indent=2))
        return os.path.abspath(filepath)

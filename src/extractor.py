"""
Core News Article Content Extractor using BeautifulSoup4 and JSON-LD / OpenGraph heuristics.
"""
import re
import json
from typing import List, Optional, Tuple
from bs4 import BeautifulSoup, Tag
from .models import Article


NOISE_TAGS = [
    "script", "style", "nav", "header", "footer", "aside", "noscript",
    "svg", "form", "iframe", "button"
]

NOISE_CLASS_PATTERNS = [
    r"ad-", r"advertisement", r"banner", r"cookie", r"popup", r"sidebar",
    r"social-share", r"comment", r"newsletter", r"related-article", r"promo",
    r"widget", r"nav-", r"footer"
]


class ArticleExtractor:
    """Extracts title, author, date, summary, and body text from news HTML."""

    def __init__(self, html: str, url: str = ""):
        self.raw_html = html
        self.url = url
        self.soup = BeautifulSoup(html, "html.parser")
        self.json_ld = self._extract_json_ld()

    def extract(self) -> Article:
        """Executes the extraction pipeline and returns a structured Article."""
        title = self._extract_title()
        author = self._extract_author()
        date = self._extract_published_date()
        summary = self._extract_summary()
        top_image = self._extract_image()
        site_name = self._extract_site_name()
        paragraphs = self._extract_paragraphs()
        content = "\n\n".join(paragraphs)

        return Article(
            url=self.url,
            title=title or "Sin título",
            content=content,
            paragraphs=paragraphs,
            author=author,
            published_date=date,
            summary=summary,
            top_image=top_image,
            site_name=site_name,
        )

    # -------------------------------------------------------------
    # 1. JSON-LD Extraction
    # -------------------------------------------------------------
    def _extract_json_ld(self) -> dict:
        """Finds and parses schema.org NewsArticle / Article JSON-LD blocks."""
        scripts = self.soup.find_all("script", type="application/ld+json")
        for script in scripts:
            if not script.string:
                continue
            try:
                data = json.loads(script.string.strip())
                # Handle @graph wrapper
                if isinstance(data, dict) and "@graph" in data:
                    for item in data["@graph"]:
                        if isinstance(item, dict) and item.get("@type") in ("NewsArticle", "Article", "BlogPosting", "Report"):
                            return item
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and item.get("@type") in ("NewsArticle", "Article", "BlogPosting", "Report"):
                            return item
                elif isinstance(data, dict) and data.get("@type") in ("NewsArticle", "Article", "BlogPosting", "Report"):
                    return data
            except Exception:
                continue
        return {}

    # -------------------------------------------------------------
    # 2. Title Extraction
    # -------------------------------------------------------------
    def _extract_title(self) -> Optional[str]:
        # Try JSON-LD first
        if self.json_ld:
            headline = self.json_ld.get("headline") or self.json_ld.get("name")
            if headline:
                return self._clean_text(headline)

        # Try OpenGraph
        og_title = self.soup.find("meta", property="og:title") or self.soup.find("meta", attrs={"name": "twitter:title"})
        if og_title and og_title.get("content"):
            return self._clean_text(og_title["content"])

        # Try main <h1>
        h1 = self.soup.find("h1")
        if h1:
            return self._clean_text(h1.get_text())

        # Fallback to <title>
        title_tag = self.soup.find("title")
        if title_tag:
            raw_title = title_tag.get_text()
            # Strip site suffix like 'Article Title - BBC News' -> 'Article Title'
            clean = re.split(r"[-|–—:]\s*(?:[A-Z][a-zA-Z\s]+)$", raw_title)[0]
            return self._clean_text(clean)

        return None

    # -------------------------------------------------------------
    # 3. Author Extraction
    # -------------------------------------------------------------
    def _extract_author(self) -> Optional[str]:
        # JSON-LD
        if self.json_ld:
            author_data = self.json_ld.get("author")
            if isinstance(author_data, list) and author_data:
                names = [a.get("name") if isinstance(a, dict) else str(a) for a in author_data if a]
                if names:
                    return ", ".join(filter(None, names))
            elif isinstance(author_data, dict):
                name = author_data.get("name")
                if name:
                    return self._clean_text(name)
            elif isinstance(author_data, str):
                return self._clean_text(author_data)

        # Meta tags
        meta_author = (
            self.soup.find("meta", attrs={"name": "author"})
            or self.soup.find("meta", property="article:author")
            or self.soup.find("meta", attrs={"name": "twitter:creator"})
        )
        if meta_author and meta_author.get("content"):
            return self._clean_text(meta_author["content"])

        # DOM Selectors for byline / author
        author_selectors = [
            '[rel="author"]', '[itemprop="author"]', '[class*="byline"]',
            '[class*="author-name"]', '[class*="author"]'
        ]
        for sel in author_selectors:
            el = self.soup.select_one(sel)
            if el:
                text = self._clean_text(el.get_text())
                if text and len(text) < 100:
                    # Clean 'By John Doe' -> 'John Doe'
                    text = re.sub(r"^(?i)by\s+", "", text).strip()
                    return text

        return None

    # -------------------------------------------------------------
    # 4. Published Date Extraction
    # -------------------------------------------------------------
    def _extract_published_date(self) -> Optional[str]:
        if self.json_ld:
            date = self.json_ld.get("datePublished") or self.json_ld.get("dateModified")
            if date:
                return str(date).strip()

        # Meta tags
        meta_date = (
            self.soup.find("meta", property="article:published_time")
            or self.soup.find("meta", property="og:article:published_time")
            or self.soup.find("meta", attrs={"name": "date"})
            or self.soup.find("meta", attrs={"name": "pubdate"})
        )
        if meta_date and meta_date.get("content"):
            return meta_date["content"].strip()

        # <time> element
        time_tag = self.soup.find("time")
        if time_tag:
            if time_tag.get("datetime"):
                return time_tag["datetime"].strip()
            return self._clean_text(time_tag.get_text())

        return None

    # -------------------------------------------------------------
    # 5. Summary / Description Extraction
    # -------------------------------------------------------------
    def _extract_summary(self) -> Optional[str]:
        if self.json_ld and self.json_ld.get("description"):
            return self._clean_text(self.json_ld["description"])

        og_desc = (
            self.soup.find("meta", property="og:description")
            or self.soup.find("meta", attrs={"name": "description"})
            or self.soup.find("meta", attrs={"name": "twitter:description"})
        )
        if og_desc and og_desc.get("content"):
            return self._clean_text(og_desc["content"])

        return None

    # -------------------------------------------------------------
    # 6. Image & Site Name
    # -------------------------------------------------------------
    def _extract_image(self) -> Optional[str]:
        if self.json_ld:
            img = self.json_ld.get("image")
            if isinstance(img, dict) and img.get("url"):
                return img["url"]
            elif isinstance(img, list) and img:
                return img[0] if isinstance(img[0], str) else img[0].get("url")
            elif isinstance(img, str):
                return img

        og_img = (
            self.soup.find("meta", property="og:image")
            or self.soup.find("meta", attrs={"name": "twitter:image"})
        )
        if og_img and og_img.get("content"):
            return og_img["content"].strip()

        return None

    def _extract_site_name(self) -> Optional[str]:
        if self.json_ld:
            publisher = self.json_ld.get("publisher")
            if isinstance(publisher, dict) and publisher.get("name"):
                return self._clean_text(publisher["name"])

        og_site = self.soup.find("meta", property="og:site_name")
        if og_site and og_site.get("content"):
            return self._clean_text(og_site["content"])

        return None

    # -------------------------------------------------------------
    # 7. Article Body Paragraphs Extraction
    # -------------------------------------------------------------
    def _extract_paragraphs(self) -> List[str]:
        # Work on a clone to safely remove noise elements
        soup_copy = BeautifulSoup(str(self.soup), "html.parser")

        # 1. Remove noise tags
        for tag in soup_copy.find_all(NOISE_TAGS):
            tag.decompose()

        # 2. Remove tags matching noise classes
        for tag in soup_copy.find_all(True, class_=True):
            classes = " ".join(tag.get("class", []))
            for pattern in NOISE_CLASS_PATTERNS:
                if re.search(pattern, classes, re.IGNORECASE):
                    tag.decompose()
                    break

        # 3. Target main container candidates
        container_selectors = [
            "article",
            '[itemprop="articleBody"]',
            '[class*="article-body"]',
            '[class*="story-body"]',
            '[class*="entry-content"]',
            '[class*="post-content"]',
            '[class*="article__body"]',
            '[class*="article-content"]',
            "main",
            '[role="main"]',
        ]

        main_container: Optional[Tag] = None
        for sel in container_selectors:
            found = soup_copy.select_one(sel)
            if found:
                # Ensure it has sufficient paragraphs
                p_tags = found.find_all("p")
                if len(p_tags) >= 2:
                    main_container = found
                    break

        # Fallback to entire body if no container matched
        target_root = main_container or soup_copy.body or soup_copy

        # 4. Extract paragraphs
        paragraphs: List[str] = []
        for p in target_root.find_all("p"):
            text = self._clean_text(p.get_text())
            # Filter out empty or trivial boilerplate paragraphs (e.g. cookies, copyright, short social prompts)
            if len(text) > 35 and not self._is_boilerplate(text):
                paragraphs.append(text)

        return paragraphs

    def _is_boilerplate(self, text: str) -> bool:
        """Filters out non-editorial boilerplate snippets."""
        lower = text.lower()
        patterns = [
            "all rights reserved", "terms of service", "privacy policy",
            "subscribe to our newsletter", "sign up for", "follow us on twitter",
            "read more:", "advertisement", "photo by", "image source:"
        ]
        return any(p in lower for p in patterns)

    def _clean_text(self, text: Optional[str]) -> str:
        """Collapses excessive whitespace and strips ends."""
        if not text:
            return ""
        return re.sub(r"\s+", " ", text).strip()

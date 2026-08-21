# 📰 News Article Web Scraper (Python + BeautifulSoup4)

A modular, robust, and extensible web scraper to extract the main content, title, author, publication date, summary, and hero images from news articles given a URL.

This project fulfills the [Web scraper to get news article content](https://www.codementor.io/projects/tool/web-scraper-to-get-news-article-content-atx32d46qe) challenge on **Codementor (DevProjects)**, including all core requirements and the structured metadata extra challenge.

---

## 🎯 Features

- 🧠 **Multi-Tier Extraction Engine**:
  - **Tier 1 (Structured Data)**: Parses `schema.org/NewsArticle` inside **JSON-LD** (`<script type="application/ld+json">`) blocks for layout-immune, high-precision extraction.
  - **Tier 2 (OpenGraph & Meta Tags)**: Extracts `og:title`, `og:description`, `og:image`, `article:author`, `article:published_time`, and Twitter Cards.
  - **Tier 3 (Semantic HTML5 & DOM Heuristics)**: Locates main article containers (`<article>`, `[itemprop="articleBody"]`, `<main>`), strips noise (`<script>`, `<style>`, `<nav>`, ads, social share widgets via `tag.decompose()`), and extracts clean editorial paragraphs.
- 🧹 **Advanced Boilerplate & Noise Filtering**: Automatically detects and ignores non-editorial text (copyright notices, newsletter signups, ads).
- 🎨 **Rich Terminal Output**: ANSI color styling with auto-wrapped text formatting suited for any terminal width.
- 💾 **Multiple Export Formats**:
  - **JSON output** (`--json` or `--save-json <path>`).
  - **Markdown output** ready for publishing (`--markdown` or `--save-md <path>`).
- 💬 **Interactive Mode**: Guided console prompt if executed without arguments.
- 🧪 **Comprehensive Test Suite**: Automated unit tests using `unittest`.

---

## 📁 Project Structure

```text
news-article-scraper/
├── src/
│   ├── __init__.py
│   ├── models.py         # Article dataclass model with JSON & Markdown exporters
│   ├── fetcher.py        # HTTP client with browser User-Agent and headers
│   ├── extractor.py      # Core extractor (JSON-LD, OpenGraph, DOM heuristics)
│   ├── formatter.py      # Terminal ANSI formatter and file exporter
│   └── cli.py            # Command-line interface and interactive menu
├── tests/
│   ├── __init__.py
│   └── test_extractor.py # Unit test suite with mock HTML fixtures
├── main.py               # Executable entry point
├── requirements.txt      # Dependencies (beautifulsoup4, lxml, httpx)
└── README.md             # Project documentation
```

---

## 🚀 Installation & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Scrape an Article to Terminal
```bash
python main.py https://www.bbc.com/news/articles/cjd47klln75o
```

### 3. Scrape and Export to Markdown
```bash
python main.py https://www.bbc.com/news/articles/cjd47klln75o --save-md output/article.md
```

### 4. Output as Structured JSON
```bash
python main.py https://www.bbc.com/news/articles/cjd47klln75o --json
```

### 5. Interactive Mode
Simply run the script without arguments:
```bash
python main.py
```

### 6. Command-Line Options
```text
options:
  -h, --help            Show this help message and exit
  --json                Print structured JSON output to stdout
  --markdown            Print Markdown formatted output to stdout
  --save-md PATH        Save extracted article to a Markdown file
  --save-json PATH      Save extracted article to a JSON file
  --no-color            Disable ANSI color styling in console
  -t, --timeout S       Network request timeout in seconds (default: 15.0)
```

---

## 🧪 Running Tests

To run the automated test suite:

```bash
python -m unittest discover -s tests
```

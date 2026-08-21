"""
CLI parser and execution controller for News Article Scraper.
"""
import argparse
import sys
from typing import List, Optional
from .fetcher import fetch_article_html
from .extractor import ArticleExtractor
from .formatter import ArticleFormatter


SAMPLE_NEWS_URLS = [
    "https://www.bbc.com/news",
    "https://techcrunch.com",
    "https://edition.cnn.com",
]


def build_parser() -> argparse.ArgumentParser:
    """Configures the command line arguments."""
    parser = argparse.ArgumentParser(
        prog="news-scraper",
        description="📰 Web Scraper to extract news article title, author, date, and body content.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  # Extraer artículo y mostrar en terminal
  python main.py https://www.bbc.com/news/articles/cjd47klln75o

  # Extraer y exportar a archivo Markdown
  python main.py https://www.bbc.com/news/articles/cjd47klln75o --save-md output/articulo.md

  # Extraer y obtener salida JSON
  python main.py https://www.bbc.com/news/articles/cjd47klln75o --json

  # Modo interactivo
  python main.py
        """,
    )

    parser.add_argument(
        "url",
        nargs="?",
        default=None,
        help="URL del artículo de noticias o ruta a un archivo HTML local.",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime la salida en formato JSON en lugar de texto enriquecido.",
    )

    parser.add_argument(
        "--markdown",
        action="store_true",
        help="Imprime la salida en formato Markdown.",
    )

    parser.add_argument(
        "--save-md",
        type=str,
        default=None,
        metavar="PATH",
        help="Guarda el artículo extraído en un archivo Markdown.",
    )

    parser.add_argument(
        "--save-json",
        type=str,
        default=None,
        metavar="PATH",
        help="Guarda el artículo extraído en un archivo JSON estructurado.",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Desactiva los colores en la consola.",
    )

    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=15.0,
        help="Tiempo de espera en segundos para la descarga (default: 15.0).",
    )

    return parser


def prompt_interactive_url() -> str:
    """Interactively prompts the user for an article URL."""
    print("=" * 65)
    print("📰 News Article Web Scraper - Modo Interactivo")
    print("=" * 65)
    print("Ingresa la URL del artículo de noticias que deseas extraer.")
    print("Ejemplos:")
    print("  • BBC News, CNN, NYTimes, TechCrunch, Reuters, El País, etc.\n")

    try:
        url = input("URL del artículo: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nOperación cancelada por el usuario.")
        sys.exit(0)

    if not url:
        print("❌ La URL no puede estar vacía.")
        sys.exit(1)

    return url


def run_cli(args: Optional[List[str]] = None) -> int:
    """Main CLI execution flow."""
    parser = build_parser()
    parsed_args = parser.parse_args(args)

    url = parsed_args.url
    if not url:
        url = prompt_interactive_url()

    try:
        # 1. Fetch HTML
        if not parsed_args.json:
            print(f"⏳ Descargando artículo de: {url} ...", file=sys.stderr)
        
        html_text, resolved_url = fetch_article_html(url, timeout=parsed_args.timeout)

        # 2. Extract structured content
        extractor = ArticleExtractor(html_text, url=resolved_url)
        article = extractor.extract()

        # 3. Format and Output
        formatter = ArticleFormatter(use_color=not parsed_args.no_color)

        if parsed_args.json:
            print(article.to_json())
        elif parsed_args.markdown:
            print(article.to_markdown())
        else:
            print(formatter.format_terminal(article))

        # 4. Save to files if requested
        if parsed_args.save_md:
            saved_path = ArticleFormatter.save_markdown(article, parsed_args.save_md)
            print(f"\n💾 Guardado como Markdown en: {saved_path}", file=sys.stderr)

        if parsed_args.save_json:
            saved_path = ArticleFormatter.save_json(article, parsed_args.save_json)
            print(f"💾 Guardado como JSON en: {saved_path}", file=sys.stderr)

        return 0

    except Exception as e:
        print(f"\n❌ Error al extraer artículo: {str(e)}", file=sys.stderr)
        return 1

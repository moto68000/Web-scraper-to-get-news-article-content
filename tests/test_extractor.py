"""
Unit tests for the News Article Extractor.
"""
import unittest
from src.extractor import ArticleExtractor
from src.models import Article


SAMPLE_JSON_LD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>AI Breakthrough in Clean Energy - Tech Chronicle</title>
    <script type="application/ld+json">
    {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": "AI Breakthrough in Clean Energy",
        "image": "https://example.com/images/solar-ai.jpg",
        "datePublished": "2024-10-15T08:00:00Z",
        "description": "Scientists discover new solar materials using machine learning simulations.",
        "author": [{
            "@type": "Person",
            "name": "Dr. Sarah Connor"
        }],
        "publisher": {
            "@type": "Organization",
            "name": "Tech Chronicle"
        }
    }
    </script>
</head>
<body>
    <header><nav><a href="/">Home</a></nav></header>
    <article>
        <h1>AI Breakthrough in Clean Energy</h1>
        <p class="byline">By Dr. Sarah Connor</p>
        <div class="article-body">
            <p>Scientists have announced a revolutionary discovery in perovskite solar cell efficiency, powered by advanced artificial intelligence algorithms.</p>
            <p>The research team simulated millions of atomic configurations in a fraction of the time traditionally required in physical laboratories.</p>
            <p class="ad-banner">Click here for cheap flights!</p>
            <p>Commercial prototypes are expected to enter manufacturing trials within the next twelve to eighteen months.</p>
        </div>
    </article>
    <footer><p>Copyright 2024 All Rights Reserved</p></footer>
</body>
</html>
"""

SAMPLE_DOM_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta property="og:title" content="Global Summit Concludes with Historic Climate Accord">
    <meta property="og:description" content="World leaders agree on aggressive carbon reduction targets for 2030.">
    <meta property="og:site_name" content="World News Daily">
    <meta name="author" content="Carlos Mendez">
</head>
<body>
    <div class="navbar">Menu Items</div>
    <div class="main-content">
        <h1>Global Summit Concludes with Historic Climate Accord</h1>
        <time datetime="2024-11-01T18:30:00Z">November 1, 2024</time>
        <div class="story-body">
            <p>Delegates from over 190 nations completed marathon negotiations this evening, signing a comprehensive treaty on emissions reductions.</p>
            <p>The accord establishes binding targets for renewable energy adoption and establishes an international fund for developing economies.</p>
            <aside class="social-share">Share this story on Facebook</aside>
            <p>Environmental organizations celebrated the outcome while urging national governments to immediately translate the commitments into legislation.</p>
        </div>
    </div>
</body>
</html>
"""


class TestArticleExtractor(unittest.TestCase):

    def test_json_ld_extraction(self):
        extractor = ArticleExtractor(SAMPLE_JSON_LD_HTML, url="https://example.com/news/solar-ai")
        article = extractor.extract()

        self.assertEqual(article.title, "AI Breakthrough in Clean Energy")
        self.assertEqual(article.author, "Dr. Sarah Connor")
        self.assertEqual(article.published_date, "2024-10-15T08:00:00Z")
        self.assertEqual(article.site_name, "Tech Chronicle")
        self.assertEqual(article.top_image, "https://example.com/images/solar-ai.jpg")
        self.assertIn("Scientists have announced a revolutionary discovery", article.content)
        self.assertIn("Commercial prototypes are expected", article.content)
        # Verify noise was filtered
        self.assertNotIn("Click here for cheap flights", article.content)
        self.assertNotIn("Copyright 2024", article.content)
        self.assertTrue(article.word_count > 20)

    def test_dom_opengraph_extraction(self):
        extractor = ArticleExtractor(SAMPLE_DOM_HTML, url="https://example.com/news/climate-summit")
        article = extractor.extract()

        self.assertEqual(article.title, "Global Summit Concludes with Historic Climate Accord")
        self.assertEqual(article.author, "Carlos Mendez")
        self.assertEqual(article.published_date, "2024-11-01T18:30:00Z")
        self.assertEqual(article.site_name, "World News Daily")
        self.assertIn("World leaders agree on aggressive carbon", article.summary)
        self.assertEqual(len(article.paragraphs), 3)
        self.assertNotIn("Share this story", article.content)

    def test_markdown_and_json_export(self):
        extractor = ArticleExtractor(SAMPLE_JSON_LD_HTML, url="https://example.com/test")
        article = extractor.extract()

        md = article.to_markdown()
        self.assertIn("# AI Breakthrough in Clean Energy", md)
        self.assertIn("**Autor:** Dr. Sarah Connor", md)

        data = article.to_dict()
        self.assertEqual(data["title"], "AI Breakthrough in Clean Energy")
        self.assertEqual(data["paragraphs_count"], 3)


if __name__ == "__main__":
    unittest.main()

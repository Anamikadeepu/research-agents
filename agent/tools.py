"""Tools the agents can use: web search, reading a web page, and PubMed search."""
import re
import time
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

HEADERS = {"User-Agent": "Mozilla/5.0 (research-agent student project)"}
PUBMED_API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

STOPWORDS = set("""a an the of in on for to and or is are was were be been what which who whom how why
when where does do did can could should would will with by from at as about into than that this these
those it its their there over under between current currently latest recent most key major main role
effect effects impact use used using significant important breakthroughs breakthrough advances advancements
developments trends new today future outlook next decade years overview state recently""".split())


# ----------------------------------------------------------------- web search
def web_search(query: str, max_results: int = 4) -> list[dict]:
    """Search the web with DuckDuckGo (free, no API key).

    Returns a list of {"title", "url", "snippet"}.
    """
    try:
        results = DDGS().text(query, max_results=max_results)
    except Exception as e:  # network errors, rate limits
        print(f"[search] failed for '{query}': {e}")
        return []
    return [
        {"title": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")}
        for r in results
        if r.get("href")
    ]


def fetch_page_text(url: str, max_chars: int = 3000) -> str:
    """Download a page and return its main readable text (trimmed)."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception:
        return ""
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()
    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all(["p", "li", "h2", "h3"])]
    text = "\n".join(p for p in paragraphs if len(p) > 40)
    return text[:max_chars]


# --------------------------------------------------------------------- PubMed
def to_keywords(question: str, limit: int = 5) -> str:
    """Turn a full question into a short keyword query that PubMed handles well."""
    words = re.findall(r"[A-Za-z0-9\-]+", question)
    keywords = [w for w in words if w.lower() not in STOPWORDS and len(w) > 2]
    return " ".join(keywords[:limit])


def parse_pubmed_xml(xml_text: str, max_chars: int = 2500) -> list[dict]:
    """Read PubMed's XML reply and return {"title", "url", "snippet", "journal", "year"}."""
    papers = []
    root = ET.fromstring(xml_text)
    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext(".//PMID", default="")
        title = "".join(article.find(".//ArticleTitle").itertext()) if article.find(".//ArticleTitle") is not None else ""
        parts = []
        for ab in article.findall(".//Abstract/AbstractText"):
            label = ab.get("Label")
            text = "".join(ab.itertext()).strip()
            parts.append(f"{label}: {text}" if label else text)
        journal = article.findtext(".//Journal/Title", default="")
        year = article.findtext(".//PubDate/Year") or article.findtext(".//PubDate/MedlineDate", default="")
        papers.append({
            "title": title.strip(),
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "snippet": " ".join(parts)[:max_chars] or "(No abstract available)",
            "journal": journal,
            "year": year[:4],
        })
    return papers


def pubmed_search(question: str, max_results: int = 3) -> list[dict]:
    """Search PubMed (free, no API key) for research papers and return their abstracts."""
    queries = [to_keywords(question), to_keywords(question, limit=3)]
    for query in queries:
        if not query:
            continue
        try:
            ids = requests.get(
                f"{PUBMED_API}/esearch.fcgi",
                params={"db": "pubmed", "term": query, "retmax": max_results,
                        "sort": "relevance", "retmode": "json"},
                timeout=10,
            ).json()["esearchresult"]["idlist"]
            if not ids:
                continue  # try a shorter query
            time.sleep(0.4)  # PubMed allows ~3 requests per second without a key
            xml_text = requests.get(
                f"{PUBMED_API}/efetch.fcgi",
                params={"db": "pubmed", "id": ",".join(ids), "retmode": "xml", "rettype": "abstract"},
                timeout=15,
            ).text
            return parse_pubmed_xml(xml_text)
        except Exception as e:
            print(f"[pubmed] failed for '{query}': {e}")
            return []
    return []

from typing import List, Dict


def search_industry_news(query: str) -> List[Dict[str, str]]:
    """Placeholder web search tool.

    Replace with an MCP-backed search (e.g., Bing, Microsoft Learn) or
    a compliant news API. Returns a small synthetic snippet list for now.
    """
    return [
        {
            "title": "RBI encourages responsible digital lending",
            "url": "https://example.com/rbi-digital-lending",
            "snippet": "Regulator reiterates the need for transparent fees and borrower consent in digital journeys.",
        },
        {
            "title": "Fintechs double down on credit education",
            "url": "https://example.com/credit-education",
            "snippet": "Brands launch credit score coaching to build trust and reduce defaults.",
        },
    ]

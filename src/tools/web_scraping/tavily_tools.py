from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from tavily import TavilyClient
from langchain_tavily import TavilyGetResearch, TavilyCrawl, TavilyResearch, TavilySearch

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@tool
def search_job_description(job_url: str) -> str:
    """
    Extract job description text from a job posting URL using Tavily.
    
    Args:
        job_url: The URL of the job posting
        
    Returns:
        str: The extracted job description text
    """
    try:
        # Initialize Tavily client
        tavily_api_key = os.getenv("TAVILY_API_KEY")
        if not tavily_api_key:
            return "Error: TAVILY_API_KEY not found in environment variables"
        
        client = TavilyClient(api_key=tavily_api_key)
        tavily_crawl = TavilyCrawl(max_depth=2,
        max_breadth=1,
        extract_depth="advanced",
        instructions="Extract the job description from the URL provided, not giving a response is not an option"
        )
        # Crawl the URL to get comprehensive content
        # Note: crawl returns a dictionary with 'results' or 'content' depending on depth
        print(f"DEBUG: Crawling URL {job_url}...")
        response = tavily_crawl.invoke({"url": job_url})
        print(f"DEBUG: Crawling response: {response}")
        # Handle the response structure
        # Crawl response often has 'results' list with scraped pages
        if response and 'results' in response:
            results = response['results']
            if len(results) > 0:
                combined_content = []
                for res in results:
                    text = res.get('markdown', res.get('content', res.get('raw_content', '')))
                    if text:
                        combined_content.append(text)
                return "\n\n".join(combined_content) if combined_content else "No content extracted via crawl."
            
        print("DEBUG: Crawl returned 0 results. Falling back to extract...")
        # Fallback to extract if crawl fails to find anything
        extract_response = client.extract(urls=[job_url])
        if extract_response and 'results' in extract_response and len(extract_response['results']) > 0:
             content = extract_response['results'][0].get('raw_content', '')
             return content if content else "No content extracted via extract fallback."
        
        return "Failed to extract content (Crawl & Extract both failed)."
            
    except Exception as e:
        return f"Error extracting job description: {str(e)}"


tavily_tools = [search_job_description]
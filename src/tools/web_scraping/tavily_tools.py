from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from tavily import TavilyClient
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
        
        # Crawl the URL to get comprehensive content
        # Note: crawl returns a dictionary with 'results' or 'content' depending on depth
        print(f"DEBUG: Crawling URL {job_url}...")
        response = client.crawl(url=job_url)
        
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


@tool
def search_web_tavily(query: str, max_results: int = 5) -> str:
    """
    Search the web using Tavily and return relevant results.
    
    Args:
        query: The search query
        max_results: Maximum number of results to return (default: 5)
        
    Returns:
        str: Formatted search results
    """
    try:
        tavily_api_key = os.getenv("TAVILY_API_KEY")
        if not tavily_api_key:
            return "Error: TAVILY_API_KEY not found in environment variables"
        
        # Use LangChain's TavilySearchResults tool
        search_tool = TavilySearchResults(
            max_results=max_results,
            api_key=tavily_api_key
        )
        
        results = search_tool.invoke({"query": query})
        
        # Format results
        formatted_results = []
        for idx, result in enumerate(results, 1):
            formatted_results.append(
                f"{idx}. {result.get('title', 'No title')}\n"
                f"   URL: {result.get('url', 'No URL')}\n"
                f"   {result.get('content', 'No content')}\n"
            )
        
        return "\n".join(formatted_results) if formatted_results else "No results found"
        
    except Exception as e:
        return f"Error performing web search: {str(e)}"


# Export tools as a list for easy integration
tavily_tools = [search_job_description, search_web_tavily]

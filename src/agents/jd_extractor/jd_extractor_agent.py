"""
Example agent that extracts job descriptions from job posting URLs using Tavily.
"""

from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

from src.tools.web_scraping import search_job_description
from src.model import gemini
from .system_prompt import system_prompt

# Load environment variables
load_dotenv()

def create_jd_extractor_agent():
    """Create an agent that extracts job descriptions from URLs"""
    
    # Initialize the LLM using existing gemini function
    llm = gemini()
    
    # Define the tools
    tools = [search_job_description]
    
    # Create the agent using LangGraph's prebuilt React agent
    agent = create_react_agent(
        model=llm,
        tools=tools,
        # messages_modifier=system_prompt 
    )
    
    return agent


def extract_job_description(job_url: str) -> str:
    """
    Extract job description from a job posting URL.
    
    Args:
        job_url: The URL of the job posting
        
    Returns:
        str: The extracted job description
    """
    agent = create_jd_extractor_agent()
    
    result = agent.invoke({
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"Extract the job description from this URL: {job_url}"
            }
        ]
    })
    
    # Extract the content from the result (get the LAST message)
    if result and "messages" in result:
        messages = result["messages"]
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, 'content'):
                content = last_message.content
                if isinstance(content, list):
                    return "".join([block.get('text', '') for block in content if isinstance(block, dict) and 'text' in block])
                return str(content)
            elif isinstance(last_message, dict) and 'content' in last_message:
                content = last_message['content']
                if isinstance(content, list):
                    return "".join([block.get('text', '') for block in content if isinstance(block, dict) and 'text' in block])
                return str(content)
    
    return str(result)


if __name__ == "__main__":
    # Example usage
    print("Job Description Extractor Agent")
    print("=" * 50)
    
    # Example job URL (replace with actual job posting URL)
    job_url = input("\nEnter job posting URL: ").strip()
    
    if job_url:
        print("\nExtracting job description...\n")
        jd = extract_job_description(job_url)
        print("\n" + "=" * 50)
        print("EXTRACTED JOB DESCRIPTION:")
        print("=" * 50)
        print(jd)
    else:
        print("No URL provided.")

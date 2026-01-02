"""
Agent that analyzes job descriptions to extract skills, functions, and summary.
"""
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

from src.model import gemini
from src.tools.web_scraping import search_job_description
from .system_prompt import system_prompt

# Load environment variables
load_dotenv()

def create_job_analyzer_agent():
    """Create the autonomous job analyzer agent"""
    llm = gemini()
    
    # Give it the power to search/extract if needed
    tools = [search_job_description]
    
    # Create ReAct agent
    agent = create_react_agent(
        model=llm,
        tools=tools,
        # Pass system prompt via invoke messages to avoid version issues
    )
    
    return agent

def analyze_job_description(jd_input: str) -> str:
    """
    Analyze a job description (Text or URL).
    
    Args:
        jd_input: The full text OR URL of the job description
        
    Returns:
        str: Structured analysis of the JD
    """
    agent = create_job_analyzer_agent()
    
    input_msg = f"Analyze this JD Input (URL or Text): {jd_input}"
    
    result = agent.invoke({
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": input_msg
            }
        ]
    })
    
    # Extract content safely
    if result and "messages" in result:
        messages = result["messages"]
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, 'content'):
                content = last_message.content
                if isinstance(content, list):
                     content = "".join([block.get('text', '') for block in content if isinstance(block, dict) and 'text' in block])
                return str(content)
            elif isinstance(last_message, dict) and 'content' in last_message:
                content = last_message['content']
                if isinstance(content, list):
                    return "".join([block.get('text', '') for block in content if isinstance(block, dict) and 'text' in block])
                return str(content)
                
    return str(result)

__all__ = ['analyze_job_description']

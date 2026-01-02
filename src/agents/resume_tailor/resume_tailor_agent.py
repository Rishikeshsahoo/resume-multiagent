"""
Resume Tailor Agent: Orchestrates the analysis and instruction generation using a LangGraph StateGraph.
"""
from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv

from src.model import gemini
from src.tools.file_handling.pdf_tools import read_file
from src.agents.job_analyzer.job_analyzer_agent import analyze_job_description
from .system_prompt import system_prompt
from langgraph.graph import MessagesState

load_dotenv()

class AgentState(MessagesState):
    jd_source: str      # URL or Text provided by user
    resume_path: str    # Path to resume PDF
    
    jd_analysis: Optional[str]
    resume_content: Optional[str]
    
    # Output
    tailoring_instructions: Optional[str]   


# --- 2. Define Nodes ---
def node_analyze_jd(state: AgentState):
    """Node: Analyzer (Autonomous) - handles URL or Text"""
    print("DEBUG: Running Job Analyzer (Autonomous)...")
    source = state["jd_source"]
    # Pass the raw source (URL or Text) directly to the agent
    analysis = analyze_job_description(source)
    return {"jd_analysis": analysis}

def node_read_resume(state: AgentState):
    """Node: Read the resume PDF content"""
    print("DEBUG: Reading Resume PDF...")
    path = state["resume_path"]
    try:
        # read_file is a LangChain Tool, so we must use .invoke
        content = read_file.invoke({"file_path": path})
        return {"resume_content": content}
    except Exception as e:
        return {"resume_content": f"Error reading resume: {str(e)}"}

def node_strategist(state: AgentState):
    """Node: The 'Tailor' - generates the final instructions"""
    print("DEBUG: Generating Tailoring Strategy...")
    
    llm = gemini()
    
    prompt = f"""
    {system_prompt}
    
    Here is the Job Description Analysis:
    {state['jd_analysis']}
    
    Here is the Candidate's Current Resume Content:
    {state['resume_content']}
    
    Please provide the Optimization Plan now.
    """
    
    response = llm.invoke(prompt)
    
    # helper to extract content string
    content = response.content
    if isinstance(content, list):
         content = "".join([block.get('text', '') for block in content if isinstance(block, dict) and 'text' in block])
         
    return {"tailoring_instructions": str(content)}


# --- 3. Build Graph ---

def create_resume_tailor_graph():
    builder = StateGraph(AgentState)
    
    # Add Nodes
    # Note: No separate extraction node anymore!
    builder.add_node("analyze_jd", node_analyze_jd)
    builder.add_node("read_resume", node_read_resume)
    builder.add_node("strategist", node_strategist)
    
    builder.add_edge(START, "analyze_jd")
    builder.add_edge("analyze_jd", "read_resume")   
    builder.add_edge("read_resume", "strategist")
    builder.add_edge("strategist", END)
    
    return builder.compile()

# --- Entry Point ---

def tailor_resume(jd_input: str, resume_path: str = "Resume.pdf") -> str:
    """
    Main entry point to tailor a resume against a JD.
    """
    app = create_resume_tailor_graph()
    
    initial_state = {
        "jd_source": jd_input,
        "resume_path": resume_path,
        "jd_text": None,
        "jd_analysis": None,
        "resume_content": None,
        "tailoring_instructions": None
    }
    
    # Invoke the graph
    result_state = app.invoke(initial_state)
    
    return result_state.get("tailoring_instructions", "No instructions generated.")

if __name__ == "__main__":
    # Simple CLI test
    print("Resume Tailor Graph CLI")
    jd = input("Enter JD URL or Text: ")
    res_path = input("Enter Resume Path (default: Resume.pdf): ") or "Resume.pdf"
    if jd:
        print(tailor_resume(jd, res_path))

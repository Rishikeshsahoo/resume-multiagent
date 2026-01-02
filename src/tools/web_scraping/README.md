# Tavily Job Description Extractor

This module provides tools to extract job descriptions from job posting URLs using the Tavily API.

## Setup

### 1. Get Tavily API Key

1. Go to [Tavily](https://tavily.com/)
2. Sign up for an account
3. Get your API key from the dashboard

### 2. Add API Key to Environment

Add your Tavily API key to your `.env` file:

```env
TAVILY_API_KEY=your_tavily_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

### 3. Install Dependencies

The required dependencies are already in `pyproject.toml`:
- `langchain-tavily>=0.2.13`

Make sure to install them:
```bash
uv sync
```

## Usage

### Option 1: Using the Tool Directly

```python
from tools.web_scraping import search_job_description

# Extract job description from a URL
result = search_job_description.invoke({
    "job_url": "https://example.com/job-posting"
})

print(result)
```

### Option 2: Using the Agent

```python
from agents.jd_extractor import extract_job_description

# Extract job description using the agent
jd_text = extract_job_description("https://example.com/job-posting")
print(jd_text)
```

### Option 3: Run the Test Script

```bash
python src/tools/web_scraping/test_tavily.py
```

### Option 4: Run the Agent Directly

```bash
python src/agents/jd_extractor/jd_extractor_agent.py
```

## Available Tools

### 1. `search_job_description(job_url: str) -> str`

Extracts the full text content from a job posting URL.

**Parameters:**
- `job_url`: The URL of the job posting

**Returns:**
- The extracted job description text

**Example:**
```python
from tools.web_scraping import search_job_description

jd = search_job_description.invoke({
    "job_url": "https://www.linkedin.com/jobs/view/123456789"
})
```

### 2. `search_web_tavily(query: str, max_results: int = 5) -> str`

Performs a general web search using Tavily.

**Parameters:**
- `query`: The search query
- `max_results`: Maximum number of results to return (default: 5)

**Returns:**
- Formatted search results with titles, URLs, and content snippets

**Example:**
```python
from tools.web_scraping import search_web_tavily

results = search_web_tavily.invoke({
    "query": "Python developer jobs in San Francisco",
    "max_results": 5
})
```

## Integration with Your Multi-Agent System

You can integrate these tools into your existing agents:

```python
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from tools import all_tools  # This now includes tavily_tools

# Create your agent with all tools
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash-exp")
agent = create_tool_calling_agent(llm, all_tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=all_tools)
```

## Example Workflow

Here's a complete workflow for extracting and processing job descriptions:

```python
from agents.jd_extractor import extract_job_description
from tools.file_handling import read_file

# 1. Extract job description from URL
job_url = "https://example.com/job-posting"
jd_text = extract_job_description(job_url)

# 2. Save to file for processing
with open("job_description.txt", "w", encoding="utf-8") as f:
    f.write(jd_text)

# 3. Process with your other agents
# ... your resume matching logic here ...
```

## Error Handling

The tools include error handling for common issues:
- Missing API key
- Invalid URLs
- Network errors
- Empty responses

All errors are returned as descriptive strings rather than raising exceptions.

## Notes

- The Tavily API has rate limits depending on your plan
- The `extract` endpoint is used for job description extraction, which provides the full page content
- For best results, use direct job posting URLs (not search results pages)

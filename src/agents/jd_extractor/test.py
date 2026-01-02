"""
Test script for the JD extractor agent
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directories to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.agents.jd_extractor.jd_extractor_agent import create_jd_extractor_agent, extract_job_description

def test_jd_extractor_agent():
    """Test the JD extractor agent with a job posting URL"""
    print("\n" + "="*60)
    print("TESTING JD EXTRACTOR AGENT")
    print("="*60)
    
    # Check if API keys are set
    if not os.getenv("GOOGLE_API_KEY"):
        print("\nERROR: GOOGLE_API_KEY not found in environment variables")
        print("Please set your GOOGLE_API_KEY in .env file")
        return False
    
    if not os.getenv("TAVILY_API_KEY"):
        print("\nERROR: TAVILY_API_KEY not found in environment variables")
        print("Please set your TAVILY_API_KEY in .env file")
        print("Get your API key from: https://tavily.com/")
        return False
    
    try:
        # Initialize the agent
        print("\n[1] Initializing JD extractor agent...")
        agent = create_jd_extractor_agent()
        print("✅ SUCCESS: Agent initialized successfully")
        print(f"Agent type: {type(agent)}")
        
        # Test job URLs (you can add more URLs here)
        test_urls = [
            "https://www.linkedin.com/jobs/collections/top-applicant/?currentJobId=4349703339"
            # Example URLs - replace with actual job posting URLs
            # "https://www.linkedin.com/jobs/view/...",
            # "https://www.indeed.com/viewjob?jk=...",
        ]
        
        # Get URL from user input if no test URLs provided
        if not test_urls:
            print("\n" + "="*60)
            print("No predefined test URLs found.")
            print("Please enter a job posting URL to test:")
            print("="*60)
            job_url = input("\nJob URL: ").strip()
            
            if not job_url:
                print("\nERROR: No URL provided")
                return False
            
            test_urls = [job_url]
        
        # Test each URL
        for idx, job_url in enumerate(test_urls, 1):
            print("\n" + "="*60)
            print(f"TEST {idx}: Extracting from URL")
            print("="*60)
            print(f"URL: {job_url}")
            
            # Method 1: Using the agent directly
            print(f"\n[2.{idx}] Method 1: Using agent.invoke()...")
            result = agent.invoke({
                "messages": [
                    {
                        "role": "user",
                        "content": f"Extract the job description from this URL: {job_url}"
                    }
                ]
            })
            
            print("\n" + "-"*60)
            print("AGENT RESPONSE (via agent.invoke)")
            print("-"*60)
            
            if result and "messages" in result:
                for message in result["messages"]:
                    if hasattr(message, 'content'):
                        print(f"\n{message.content}")
                    elif isinstance(message, dict) and 'content' in message:
                        print(f"\n{message['content']}")
                    else:
                        print(f"\n{message}")
            else:
                print(result)
            
            # Method 2: Using the convenience function
            print(f"\n[3.{idx}] Method 2: Using extract_job_description()...")
            jd_text = extract_job_description(job_url)
            
            print("\n" + "-"*60)
            print("JOB DESCRIPTION (via convenience function)")
            print("-"*60)
            print(f"\n{jd_text}")
            
            # Save to file option
            print("\n" + "-"*60)
            save = input("\nDo you want to save this JD to a file? (y/n): ").strip().lower()
            if save == 'y':
                filename = input("Enter filename (e.g., job_description.txt): ").strip()
                if filename:
                    output_path = os.path.join(
                        os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')),
                        filename
                    )
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(jd_text)
                    print(f"✅ Saved to: {output_path}")
        
        print("\n" + "="*60)
        print("✅ SUCCESS: All tests completed!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_tool_directly():
    """Test the Tavily tool directly without the agent"""
    print("\n" + "="*60)
    print("TESTING TAVILY TOOL DIRECTLY")
    print("="*60)
    
    # Check if API key is set
    if not os.getenv("TAVILY_API_KEY"):
        print("\nERROR: TAVILY_API_KEY not found in environment variables")
        return False
    
    try:
        from src.tools.web_scraping import search_job_description
        
        print("\n[1] Tool imported successfully")
        
        # Get URL from user
        job_url = input("\nEnter job posting URL: ").strip()
        
        if not job_url:
            print("\nERROR: No URL provided")
            return False
        
        print(f"\n[2] Extracting content from: {job_url}")
        
        # Invoke the tool directly
        result = search_job_description.invoke({"job_url": job_url})
        
        print("\n" + "="*60)
        print("EXTRACTED CONTENT")
        print("="*60)
        print(f"\n{result}")
        
        print("\n" + "="*60)
        print("✅ SUCCESS: Tool test completed!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("JD EXTRACTOR TEST SUITE")
    print("="*60)
    print("\nSelect test mode:")
    print("1. Test full agent (recommended)")
    print("2. Test Tavily tool directly")
    print("3. Run both tests")
    
    choice = input("\nEnter choice (1/2/3): ").strip()
    
    success = False
    
    if choice == "1":
        success = test_jd_extractor_agent()
    elif choice == "2":
        success = test_tool_directly()
    elif choice == "3":
        print("\n" + "="*60)
        print("RUNNING BOTH TESTS")
        print("="*60)
        success1 = test_tool_directly()
        success2 = test_jd_extractor_agent()
        success = success1 and success2
    else:
        print("\nInvalid choice. Running full agent test by default.")
        success = test_jd_extractor_agent()
    
    exit(0 if success else 1)

"""
Test script for the Resume Tailor Agent.
"""
import os
import sys
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.agents.resume_tailor.resume_tailor_agent import tailor_resume

# Load env
load_dotenv()

def test_tailor():
    print("="*60)
    print("TESTING RESUME TAILOR AGENT")
    print("="*60)
    
    # Check keys
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY missing")
        return
    
    # 1. Ask for input type
    print("\nSelect Input Type:")
    print("1. Job URL")
    print("2. Job Text (Paste)")
    
    choice = input("Choice (1/2): ").strip()
    
    jd_input = ""
    if choice == "1":
        jd_input = input("Enter JD URL: ").strip()
    else:
        print("Enter JD Text (Press Ctrl+Z/D and Enter to finish):")
        # Multi-line input
        lines = []
        try:
            while True:
                line = input()
                lines.append(line)
        except EOFError:
            pass
        jd_input = "\n".join(lines)
    
    if not jd_input:
        print("No input provided.")
        return

    # Check for Resume.pdf
    resume_path = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')), "Resume.pdf")
    if not os.path.exists(resume_path):
        print(f"Warning: 'Resume.pdf' not found at {resume_path}")
        resume_path = input("Enter absolute path to Resume PDF: ").strip()
    
    print(f"\nUsing Resume: {resume_path}")
    print(f"Analyzing JD...")
    
    try:
        instructions = tailor_resume(jd_input, resume_path)
        
        print("\n" + "="*60)
        print("OPTIMIZATION INSTRUCTIONS")
        print("="*60)
        print(instructions)
        print("="*60)
        
        # Save to file
        output_file = "tailored_instructions.md"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(instructions)
        print(f"\nInstructions saved to: {os.path.abspath(output_file)}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_tailor()

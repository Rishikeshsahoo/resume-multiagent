"""
Example: Complete workflow for extracting job descriptions and matching with resumes
"""

from dotenv import load_dotenv
from agents.jd_extractor import extract_job_description
from tools.file_handling import read_file

load_dotenv()

def main():
    """
    Example workflow:
    1. User provides a job posting URL
    2. Extract the job description using Tavily
    3. Process the JD with your resume matching logic
    """
    
    print("=" * 70)
    print("JOB DESCRIPTION EXTRACTOR - Example Workflow")
    print("=" * 70)
    
    # Step 1: Get job URL from user
    job_url = input("\nEnter the job posting URL: ").strip()
    
    if not job_url:
        print("No URL provided. Exiting.")
        return
    
    # Step 2: Extract job description
    print("\n📥 Extracting job description from URL...")
    print(f"URL: {job_url}\n")
    
    try:
        jd_text = extract_job_description(job_url)
        
        print("\n" + "=" * 70)
        print("✅ JOB DESCRIPTION EXTRACTED SUCCESSFULLY")
        print("=" * 70)
        print(jd_text)
        print("\n" + "=" * 70)
        
        # Step 3: Save to file (optional)
        save = input("\nDo you want to save this to a file? (y/n): ").strip().lower()
        if save == 'y':
            filename = input("Enter filename (e.g., job_description.txt): ").strip()
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(jd_text)
                print(f"✅ Saved to {filename}")
        
        # Step 4: Next steps
        print("\n" + "=" * 70)
        print("NEXT STEPS:")
        print("=" * 70)
        print("1. Use this JD text with your resume matching agent")
        print("2. Compare with candidate resumes")
        print("3. Generate tailored resume recommendations")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()

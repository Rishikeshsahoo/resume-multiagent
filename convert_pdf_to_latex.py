import fitz  # pymupdf
import os
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv
from src.model.gemini.gemini import gemini

# Load environment variables
load_dotenv()

def extract_text_from_pdf(pdf_path):
    """Extracts text from a PDF file."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def convert_to_latex(text):
    """Converts resume text to LaTeX using Gemini."""
    llm = gemini()
    
    system_prompt = """You are an expert LaTeX developer and resume writer. 
    Your task is to convert the provided resume text into a professional, high-quality LaTeX document.
    
    Follow these strict guidelines:
    1.  **Structure**: Create a valid, compilable LaTeX document. Start with `\\documentclass{article}` and end with `\\end{document}`.
    2.  **Formatting**: Use packages like `geometry` (for margins), `enumitem` (for lists), `hyperref` (for links), and `titlesec` (for section headers) to create a modern look.
    3.  **Content**: accurately preserve the content from the text. Do not invent new information.
    4.  **Layout**:
        -   Header: Name (Large), Contact Info (Centered)
        -   Sections: Experience, Education, Skills, Projects (if applicable)
        -   Use clearly defined sections with rules or shading if appropriate.
    5.  **Output**: Return ONLY the raw LaTeX code. Do not include markdown code blocks (```latex ... ```) or explanations. Just the code.
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Here is the resume text to convert:\n\n{text}")
    ]
    
    response = llm.invoke(messages)
    return response.content

def main():
    input_pdf = "Resume.pdf"
    output_tex = "Resume.tex"
    
    if not os.path.exists(input_pdf):
        print(f"Error: {input_pdf} not found.")
        return

    print(f"Extracting text from {input_pdf}...")
    extracted_text = extract_text_from_pdf(input_pdf)
    
    print("Generating LaTeX with Gemini...")
    latex_code = convert_to_latex(extracted_text)
    
    # Clean up potentially markdown formatted code block if the LLM ignores instructions
    if latex_code.startswith("```latex"):
        latex_code = latex_code.replace("```latex", "", 1)
    if latex_code.startswith("```"):
         latex_code = latex_code.replace("```", "", 1)
    if latex_code.endswith("```"):
         latex_code = latex_code.rsplit("```", 1)[0]
    
    print(f"Saving to {output_tex}...")
    with open(output_tex, "w") as f:
        f.write(latex_code.strip())
        
    print("Done! You can now compile Resume.tex with pdflatex.")

if __name__ == "__main__":
    main()

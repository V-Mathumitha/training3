import ast
from typing import List
from openai import AsyncOpenAI
import os
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(dotenv_path=env_path)

client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def parse_ast(code: str) -> List[str]:
    """Parses code using AST and returns a list of issues found."""
    issues = []
    try:
        tree = ast.parse(code)
        # Walk AST to find function definitions missing docstrings
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not ast.get_docstring(node):
                    issues.append(f"Function '{node.name}' is missing a docstring at line {node.lineno}.")

        if not issues:
            issues.append("AST Parsing successful. No basic structural issues found.")

    except SyntaxError as e:
        issues.append(f"SyntaxError: {str(e)} at line {e.lineno}, offset {e.offset}")
    except Exception as e:
        issues.append(f"AST Error: {str(e)}")

    return issues

async def generate_initial_review(code: str, ast_findings: List[str]) -> str:
    """Uses OpenAI to provide an initial code review based on code and AST findings."""
    ast_text = "\n".join(ast_findings)
    prompt = f"""
    You are an expert Python code reviewer.
    Below is a python code snippet submitted for review.
    
    AST Analysis Findings:
    {ast_text}

    Code:
    ```python
    {code}
    ```

    Please provide a concise, constructive code review. Note any bugs, potential optimizations, and best practices. Use Markdown formatting.
    """
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful Python code reviewer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error communicating with OpenAI API: {str(e)}"

async def analyze_and_reflect(code: str, initial_review: str) -> str:
    """Uses OpenAI to reflect on the initial review and improve it."""
    prompt = f"""
    You are an expert meta-reviewer.
    You provided the following code review for a Python snippet.
    
    Code:
    ```python
    {code}
    ```
    
    Initial Review:
    {initial_review}
    
    Please reflect on your initial review:
    1. Are there any false positives or hallucinations?
    2. Can the suggestions be made more specific and actionable?
    3. Did you miss any critical security or performance issues?
    
    Provide the FINAL, refined and improved version of the code review. Clearly note what you improved compared to the initial review at the top. Use Markdown formatting.
    """
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert code reviewer refining your own review."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error communicating with OpenAI API during reflection: {str(e)}"

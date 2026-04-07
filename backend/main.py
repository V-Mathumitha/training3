from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import analyzer
import os
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(dotenv_path=env_path)

app = FastAPI(title="Self-Reflecting Code Review Agent")

@app.get("/")
def read_root():
    return {"status": "Running", "message": "Self-Reflecting Code Review API is active! Please use the frontend UI to interact, or visit /docs for the API swagger."}

# Allow CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CodeRequest(BaseModel):
    code: str

class ReviewResponse(BaseModel):
    ast_findings: list[str]
    initial_review: str
    reflected_review: str

@app.post("/api/review", response_model=ReviewResponse)
async def review_code(request: CodeRequest):
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty.")
    
    # Check if API key is set
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        raise HTTPException(status_code=500, detail="OpenAI API key not configured. Please set OPENAI_API_KEY in .env.")

    # 1. Parse AST
    ast_findings = analyzer.parse_ast(request.code)
    
    # 2. Initial AI Review
    initial_review = await analyzer.generate_initial_review(request.code, ast_findings)
    
    # 3. AI Self-Reflection
    reflected_review = await analyzer.analyze_and_reflect(request.code, initial_review)
    
    return ReviewResponse(
        ast_findings=ast_findings,
        initial_review=initial_review,
        reflected_review=reflected_review
    )

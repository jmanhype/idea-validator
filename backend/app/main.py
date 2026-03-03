"""
Main FastAPI application for idea validator.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sqlite3
import json
from pathlib import Path
import logging

from models.idea import BusinessIdea
from schemas.idea import Assumption, Competitor, AnalysisResult, Score, ValidationReport

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Idea Validator API",
    description="Simple, fast business idea validation platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
DB_PATH = Path("idea_validator.db")


@asynccontextmanager
async def get_db():
    """Database connection context manager."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Initialize database tables."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ideas (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                problem TEXT NOT NULL,
                solution TEXT NOT NULL,
                target_market TEXT NOT NULL,
                assumptions TEXT,
                revenue_model TEXT,
                competitive_landscape TEXT,
                key_metrics TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS assumptions (
                id TEXT PRIMARY KEY,
                idea_id TEXT NOT NULL,
                text TEXT NOT NULL,
                level TEXT NOT NULL,
                confidence REAL NOT NULL,
                risk_score REAL NOT NULL,
                evidence TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (idea_id) REFERENCES ideas(id) ON DELETE CASCADE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS competitors (
                id TEXT PRIMARY KEY,
                idea_id TEXT NOT NULL,
                name TEXT NOT NULL,
                url TEXT,
                strengths TEXT,
                weaknesses TEXT,
                market_share TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (idea_id) REFERENCES ideas(id) ON DELETE CASCADE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                idea_id TEXT NOT NULL,
                module TEXT NOT NULL,
                result TEXT NOT NULL,
                confidence REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (idea_id) REFERENCES ideas(id) ON DELETE CASCADE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                idea_id TEXT PRIMARY KEY,
                problem_solution_fit REAL NOT NULL,
                market_potential REAL NOT NULL,
                competition REAL NOT NULL,
                technical_feasibility REAL NOT NULL,
                financial_viability REAL NOT NULL,
                overall_score REAL NOT NULL,
                rationale TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (idea_id) REFERENCES ideas(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        logger.info("Database initialized")


# Initialize database on startup
init_db()


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Idea Validator API",
        "version": "1.0.0",
        "status": "online"
    }


@app.post("/api/ideas", response_model=BusinessIdea)
async def create_idea(idea: BusinessIdea):
    """Create a new business idea."""
    idea_id = idea.id if idea.id else f"idea_{hash(idea.title)}"
    
    async with get_db() as conn:
        # Store idea
        conn.execute(
            """
            INSERT INTO ideas (id, title, problem, solution, target_market, assumptions, revenue_model, competitive_landscape, key_metrics, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (
                idea_id,
                idea.title,
                idea.problem,
                idea.solution,
                idea.target_market,
                json.dumps(idea.assumptions),
                idea.revenue_model,
                json.dumps(idea.competitive_landscape),
                json.dumps(idea.key_metrics)
            )
        )
        conn.commit()
    
    logger.info(f"Created idea: {idea_id}")
    return BusinessIdea(id=idea_id, **idea.dict(exclude={'id'}))


@app.get("/api/ideas/{idea_id}", response_model=BusinessIdea)
async def get_idea(idea_id: str):
    """Get a business idea by ID."""
    async with get_db() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT id, title, problem, solution, target_market, assumptions, revenue_model, competitive_landscape, key_metrics, created_at FROM ideas WHERE id = ?",
            (idea_id,)
        ).fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Idea not found")
        
        return BusinessIdea(
            id=row["id"],
            title=row["title"],
            problem=json.loads(row["assumptions"]) if row["assumptions"] else [],
            solution=row["solution"],
            target_market=row["target_market"],
            assumptions=json.loads(row["assumptions"]) if row["assumptions"] else [],
            revenue_model=row["revenue_model"],
            competitive_landscape=json.loads(row["competitive_landscape"]) if row["competitive_landscape"] else [],
            key_metrics=json.loads(row["key_metrics"]) if row["key_metrics"] else [],
            created_at=row["created_at"]
        )


@app.get("/api/ideas")
async def list_ideas():
    """List all ideas."""
    async with get_db() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT id, title, problem, solution, target_market, created_at FROM ideas ORDER BY created_at DESC").fetchall()
        
        return [
            BusinessIdea(
                id=row["id"],
                title=row["title"],
                problem=row["problem"],
                solution=row["solution"],
                target_market=row["target_market"],
                assumptions=[],
                revenue_model=row["revenue_model"],
                competitive_landscape=[],
                key_metrics=[],
                created_at=row["created_at"]
            )
            for row in rows
        ]


@app.delete("/api/ideas/{idea_id}")
async def delete_idea(idea_id: str):
    """Delete an idea by ID."""
    async with get_db() as conn:
        conn.execute("DELETE FROM ideas WHERE id = ?", (idea_id,))
        conn.commit()
    
    logger.info(f"Deleted idea: {idea_id}")
    return {"message": "Idea deleted"}


@app.post("/api/analyses/{idea_id}")
async def run_analysis(idea_id: str):
    """Run full analysis on an idea."""
    # Get idea
    async with get_db() as conn:
        conn.row_factory = sqlite3.Row
        idea_row = conn.execute(
            "SELECT title, problem, solution, target_market, assumptions, revenue_model, competitive_landscape, key_metrics FROM ideas WHERE id = ?",
            (idea_id,)
        ).fetchone()
        
        if not idea_row:
            raise HTTPException(status_code=404, detail="Idea not found")
        
        idea_data = dict(idea_row)
        
        # Store analyses
        analyses = []
        
        # Module 1: Assumptions
        assumptions_analysis = analyze_assumptions(idea_data)
        conn.execute(
            "INSERT INTO analyses (id, idea_id, module, result, confidence, created_at) VALUES (?, ?, 'assumptions', ?, ?, CURRENT_TIMESTAMP)",
            (f"{idea_id}_assumptions", idea_id, json.dumps(assumptions_analysis), 0.9, )
        )
        analyses.append(assumptions_analysis)
        
        # Module 2: Market Research
        market_analysis = analyze_market(idea_data)
        conn.execute(
            "INSERT INTO analyses (id, idea_id, module, result, confidence, created_at) VALUES (?, ?, 'market', ?, ?, CURRENT_TIMESTAMP)",
            (f"{idea_id}_market", idea_id, json.dumps(market_analysis), 0.85, )
        )
        analyses.append(market_analysis)
        
        # Module 3: Technical Feasibility
        technical_analysis = analyze_technical(idea_data)
        conn.execute(
            "INSERT INTO analyses (id, idea_id, module, result, confidence, created_at) VALUES (?, ?, 'technical', ?, ?, CURRENT_TIMESTAMP)",
            (f"{idea_id}_technical", idea_id, json.dumps(technical_analysis), 0.7, )
        )
        analyses.append(technical_analysis)
        
        # Module 4: Financial Viability
        financial_analysis = analyze_financial(idea_data)
        conn.execute(
            "INSERT INTO analyses (id, idea_id, module, result, confidence, created_at) VALUES (?, ?, 'financial', ?, ?, CURRENT_TIMESTAMP)",
            (f"{idea_id}_financial", idea_id, json.dumps(financial_analysis), 0.8, )
        )
        analyses.append(financial_analysis)
        
        # Module 5: Risk Assessment
        risk_analysis = analyze_risk(idea_data)
        conn.execute(
            "INSERT INTO analyses (id, idea_id, module, result, confidence, created_at) VALUES (?, ?, 'risk', ?, ?, CURRENT_TIMESTAMP)",
            (f"{idea_id}_risk", idea_id, json.dumps(risk_analysis), 0.75, )
        )
        analyses.append(risk_analysis)
        
        # Calculate overall score
        score = calculate_score(idea_data, analyses)
        
        conn.execute(
            """
            INSERT INTO scores (idea_id, problem_solution_fit, market_potential, competition, technical_feasibility, financial_viability, overall_score, rationale, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (
                idea_id,
                score.problem_solution_fit,
                score.market_potential,
                score.competition,
                score.technical_feasibility,
                score.financial_viability,
                score.overall_score,
                score.rationale
            )
        )
        
        conn.commit()
    
    logger.info(f"Analysis completed for idea: {idea_id}")
    return {"idea_id": idea_id, "status": "completed"}


@app.get("/api/analyses/{idea_id}")
async def get_analysis(idea_id: str):
    """Get analysis results for an idea."""
    async with get_db() as conn:
        conn.row_factory = sqlite3.Row
        analyses_rows = conn.execute(
            "SELECT id, module, result, confidence, created_at FROM analyses WHERE idea_id = ? ORDER BY created_at",
            (idea_id,)
        ).fetchall()
        
        score_row = conn.execute(
            "SELECT * FROM scores WHERE idea_id = ?",
            (idea_id,)
        ).fetchone()
        
        if not score_row:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        return {
            "idea_id": idea_id,
            "analyses": [
                {
                    "id": row["id"],
                    "module": row["module"],
                    "result": json.loads(row["result"]) if row["result"] else {},
                    "confidence": row["confidence"],
                    "created_at": row["created_at"]
                }
                for row in analyses_rows
            ],
            "score": {
                "problem_solution_fit": score_row["problem_solution_fit"],
                "market_potential": score_row["market_potential"],
                "competition": score_row["competition"],
                "technical_feasibility": score_row["technical_feasibility"],
                "financial_viability": score_row["financial_viability"],
                "overall_score": score_row["overall_score"],
                "rationale": score_row["rationale"]
            }
        }


# Analysis modules (simplified, rule-based)

def analyze_assumptions(idea: dict) -> dict:
    """Analyze business assumptions."""
    assumptions = idea.get("assumptions", [])
    
    if not assumptions:
        return {"status": "no_assumptions", "message": "No assumptions provided"}
    
    assumptions_list = []
    for i, assumption in enumerate(assumptions[:5]):  # Top 5
        level_score = 3.0  # Default neutral
        risk_score = 5.0  # Default medium risk
        
        # Simple heuristics
        if "clear" in assumption.lower():
            level_score = 1.0
            risk_score = 3.0
        elif "uncertain" in assumption.lower() or "might" in assumption.lower():
            level_score = 2.0
            risk_score = 6.0
        elif "assume" in assumption.lower() or "assume that" in assumption.lower():
            level_score = 3.0
            risk_score = 7.0
        
        assumptions_list.append({
            "id": f"assump_{i}",
            "text": assumption,
            "level": str(int(level_score)),
            "confidence": 1.0 - (level_score * 0.2),  # Higher level = lower confidence
            "risk_score": risk_score
        })
    
    return {"assumptions": assumptions_list}


def analyze_market(idea: dict) -> dict:
    """Analyze market potential."""
    target = idea.get("target_market", "")
    competition = idea.get("competitive_landscape", [])
    
    # Simple market scoring
    market_score = 5.0  # Default
    
    if not target or len(target) < 10:
        market_score -= 1.0
    
    if len(competition) > 3:
        market_score -= 0.5
    
    if len(competition) > 5:
        market_score -= 1.0
    
    return {
        "target_market": target,
        "competition_count": len(competition),
        "market_score": max(0.0, min(10.0, market_score)),
        "insights": f"Target market appears {'clear' if target else 'unclear'}. {len(competition)} competitors identified."
    }


def analyze_technical(idea: dict) -> dict:
    """Analyze technical feasibility."""
    problem = idea.get("problem", "")
    solution = idea.get("solution", "")
    
    # Simple feasibility scoring
    tech_score = 5.0  # Default
    
    # Check if solution addresses problem
    if problem and solution and len(solution) > len(problem) * 2:
        tech_score += 1.0
    
    # Check complexity keywords
    complexity_indicators = ["AI", "blockchain", "VR", "AR", "ML", "quantum"]
    for indicator in complexity_indicators:
        if indicator in solution.lower():
            tech_score -= 0.5
    
    return {
        "problem_statement": problem,
        "solution_complexity": "high" if any(indicator in solution.lower()) else "medium",
        "tech_score": max(0.0, min(10.0, tech_score)),
        "insights": f"Solution is {'complex' if any(indicator in solution.lower()) else 'standard'}."
    }


def analyze_financial(idea: dict) -> dict:
    """Analyze financial viability."""
    revenue_model = idea.get("revenue_model", "")
    solution = idea.get("solution", "")
    
    # Simple financial scoring
    fin_score = 5.0  # Default
    
    # Check if revenue model is clear
    if "subscription" in revenue_model.lower() or "saas" in revenue_model.lower():
        fin_score += 1.0
    elif "one-time" in revenue_model.lower():
        fin_score -= 0.5
    
    # Check if solution mentions pricing
    if solution and "pricing" in solution.lower():
        fin_score += 0.5
    
    return {
        "revenue_model": revenue_model,
        "model_type": "recurring" if "subscription" in revenue_model.lower() or "saas" in revenue_model.lower() else "transactional",
        "fin_score": max(0.0, min(10.0, fin_score)),
        "insights": f"Revenue model appears {'recurring' if 'subscription' in revenue_model.lower() or 'saas' in revenue_model.lower() else 'transactional'}."
    }


def analyze_risk(idea: dict) -> dict:
    """Analyze risks."""
    problem = idea.get("problem", "")
    solution = idea.get("solution", "")
    competition = idea.get("competitive_landscape", [])
    
    # Simple risk scoring
    risk_score = 5.0  # Default low risk
    
    # Check problem complexity
    if problem and len(problem) > 500:
        risk_score -= 1.0
    
    # Check if solution is vague
    if solution and len(solution) < 50:
        risk_score -= 1.0
    
    # Check competition
    if len(competition) > 5:
        risk_score -= 0.5
    
    risks = []
    if risk_score < 3.0:
        risks.append("Low risk: well-defined problem and solution")
    elif risk_score < 5.0:
        risks.append("Medium risk: some uncertainty in assumptions")
    else:
        risks.append("High risk: unclear problem or significant competition")
    
    return {
        "risk_score": risk_score,
        "risks": risks,
        "insights": f"Risk level: {'low' if risk_score < 3 else 'medium' if risk_score < 5 else 'high'}."
    }


def calculate_score(idea: dict, analyses: list) -> Score:
    """Calculate overall validation score."""
    # Extract scores from analyses
    scores = {}
    for analysis in analyses:
        if analysis["module"] == "assumptions":
            scores["assumptions"] = 9.0  # Assumptions always valid
        elif analysis["module"] == "market":
            scores["market"] = analysis["result"].get("market_score", 5.0)
        elif analysis["module"] == "technical":
            scores["technical"] = analysis["result"].get("tech_score", 5.0)
        elif analysis["module"] == "financial":
            scores["financial"] = analysis["result"].get("fin_score", 5.0)
        elif analysis["module"] == "risk":
            risk_score = analysis["result"].get("risk_score", 5.0)
            scores["risk"] = 10.0 - risk_score  # Invert: high risk = low score
    
    # Calculate weighted average
    # Weights: problem_solution (20%), market (20%), technical (20%), financial (20%), risk (20%)
    problem_solution_fit = scores.get("assumptions", 9.0) * 0.2
    market_potential = scores.get("market", 5.0) * 0.2
    technical_feasibility = scores.get("technical", 5.0) * 0.2
    financial_viability = scores.get("financial", 5.0) * 0.2
    competition = 10.0 - scores.get("risk", 5.0)  # Inverted risk score
    
    overall_score = (
        problem_solution_fit +
        market_potential +
        technical_feasibility +
        financial_viability +
        competition * 0.2  # 20% weight
    )
    
    rationale_parts = [
        f"Problem-solution fit: {problem_solution_fit:.1f} (assumptions valid)",
        f"Market potential: {market_potential:.1f}",
        f"Technical feasibility: {technical_feasibility:.1f}",
        f"Financial viability: {financial_viability:.1f}",
        f"Competition (inverted risk): {competition:.1f}"
    ]
    
    return Score(
        idea_id=idea.get("id", ""),
        problem_solution_fit=problem_solution_fit,
        market_potential=market_potential,
        competition=competition,
        technical_feasibility=technical_feasibility,
        financial_viability=financial_viability,
        overall_score=round(overall_score, 1),
        rationale="\n".join(rationale_parts)
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

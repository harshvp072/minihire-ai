"""
AI Agent service using google-genai SDK with function calling.

The agent can invoke these backend tools:
  1. search_jobs          — search job listings by criteria
  2. analyze_resume       — summarize candidate's extracted profile
  3. compare_resume_with_job — compute match for a specific job
  4. identify_skill_gaps  — list skills candidate is missing for a job

Security:
  - All tool arguments are validated before execution.
  - The model cannot execute arbitrary Python code or SQL.
  - Tool execution happens on the backend only.
"""
import asyncio
import json
import logging
from typing import Any

from google import genai
from google.genai import types as genai_types
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.candidate import Candidate
from app.models.job import Job
from app.schemas.agent import AgentChatRequest, AgentChatResponse, ToolCall
from app.services.recommendation_service import RecommendationService

logger = logging.getLogger(__name__)
settings = get_settings()

# ─── Tool declarations ────────────────────────────────────────────────────────

_TOOL_DECLARATIONS = [
    genai_types.FunctionDeclaration(
        name="search_jobs",
        description=(
            "Search job listings by skills, location, and experience level. "
            "Use when the user asks to find jobs or opportunities."
        ),
        parameters={
            "type": "object",
            "properties": {
                "skills": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Skills to search for (e.g. ['Python', 'FastAPI'])",
                },
                "location": {
                    "type": "string",
                    "description": "City or region (e.g. 'Bengaluru', 'Remote')",
                },
                "experience_level": {
                    "type": "string",
                    "description": "One of: intern, junior, mid, senior",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default 5, max 20)",
                },
            },
            "required": [],
        },
    ),
    genai_types.FunctionDeclaration(
        name="analyze_resume",
        description="Retrieve and summarize a candidate's parsed resume profile.",
        parameters={
            "type": "object",
            "properties": {
                "candidate_id": {
                    "type": "integer",
                    "description": "The candidate's database ID",
                }
            },
            "required": ["candidate_id"],
        },
    ),
    genai_types.FunctionDeclaration(
        name="compare_resume_with_job",
        description=(
            "Compare a candidate's resume against a specific job and "
            "return a match score with explanation."
        ),
        parameters={
            "type": "object",
            "properties": {
                "candidate_id": {
                    "type": "integer",
                    "description": "The candidate's database ID",
                },
                "job_id": {
                    "type": "integer",
                    "description": "The job's database ID",
                },
            },
            "required": ["candidate_id", "job_id"],
        },
    ),
    genai_types.FunctionDeclaration(
        name="identify_skill_gaps",
        description=(
            "Identify skills the candidate is missing compared to a job's requirements."
        ),
        parameters={
            "type": "object",
            "properties": {
                "candidate_id": {
                    "type": "integer",
                    "description": "The candidate's database ID",
                },
                "job_id": {
                    "type": "integer",
                    "description": "The job's database ID",
                },
            },
            "required": ["candidate_id", "job_id"],
        },
    ),
]

_SYSTEM_INSTRUCTION = (
    "You are MiniHire AI, a helpful career assistant. "
    "Help users find jobs, analyze resumes, and understand skill gaps. "
    "Use the available tools to answer questions with real data. "
    "Be concise and professional. "
    "If a tool requires a candidate_id and none is provided, "
    "ask the user to provide it or upload their resume first."
)


class AgentService:
    def __init__(self, db: Session) -> None:
        self._db = db

    async def chat(self, request: AgentChatRequest) -> AgentChatResponse:
        """Process a user message using Gemini function calling."""
        if not settings.gemini_api_key:
            return AgentChatResponse(
                response=(
                    "The AI agent requires a Gemini API key. "
                    "Please configure GEMINI_API_KEY in your .env file."
                ),
                tool_calls=[],
                candidate_id=request.candidate_id,
            )

        client = genai.Client(api_key=settings.gemini_api_key)
        tools = genai_types.Tool(function_declarations=_TOOL_DECLARATIONS)

        # Build conversation history
        contents: list[genai_types.Content] = []
        for msg in request.conversation_history:
            role = "user" if msg.role == "user" else "model"
            contents.append(genai_types.Content(
                role=role,
                parts=[genai_types.Part.from_text(msg.content)],
            ))

        # Add current user message (with optional candidate context)
        user_msg = request.message
        if request.candidate_id:
            user_msg = f"[Context: Candidate ID = {request.candidate_id}]\n{request.message}"

        contents.append(genai_types.Content(
            role="user",
            parts=[genai_types.Part.from_text(user_msg)],
        ))

        config = genai_types.GenerateContentConfig(
            system_instruction=_SYSTEM_INSTRUCTION,
            tools=[tools],
            temperature=0.2,
        )

        tool_calls_made: list[ToolCall] = []
        final_response = ""
        max_turns = 5  # prevent infinite tool-calling loops

        for _ in range(max_turns):
            response = await asyncio.to_thread(
                client.models.generate_content,
                model=settings.gemini_model,
                contents=contents,
                config=config,
            )

            # Check for function calls in response
            fn_calls = []
            for part in response.candidates[0].content.parts:
                if hasattr(part, "function_call") and part.function_call:
                    fn_calls.append(part.function_call)

            if not fn_calls:
                # Terminal: extract text response
                final_response = response.text or "I couldn't generate a response."
                break

            # Append model's function call turn
            contents.append(response.candidates[0].content)

            # Execute tools and collect results
            tool_response_parts = []
            for fn_call in fn_calls:
                tool_name = fn_call.name
                args = dict(fn_call.args) if fn_call.args else {}

                # Inject candidate_id from request if missing
                if "candidate_id" not in args and request.candidate_id:
                    args["candidate_id"] = request.candidate_id

                logger.info("Agent calling tool: %s(%s)", tool_name, args)

                try:
                    tool_result = await self._execute_tool(tool_name, args)
                except Exception as exc:
                    logger.error("Tool %s failed: %s", tool_name, exc)
                    tool_result = {"error": str(exc)}

                tool_calls_made.append(ToolCall(
                    tool_name=tool_name,
                    arguments=args,
                    result=tool_result,
                ))

                tool_response_parts.append(
                    genai_types.Part.from_function_response(
                        name=tool_name,
                        response={"result": json.dumps(tool_result, default=str)},
                    )
                )

            # Append tool responses as a user turn
            contents.append(genai_types.Content(
                role="user",
                parts=tool_response_parts,
            ))
        else:
            final_response = "I reached the maximum number of tool calls."

        return AgentChatResponse(
            response=final_response,
            tool_calls=tool_calls_made,
            candidate_id=request.candidate_id,
        )

    # ── Tool implementations ──────────────────────────────────────────────────

    async def _execute_tool(self, name: str, args: dict[str, Any]) -> Any:
        dispatch = {
            "search_jobs": self._tool_search_jobs,
            "analyze_resume": self._tool_analyze_resume,
            "compare_resume_with_job": self._tool_compare,
            "identify_skill_gaps": self._tool_skill_gaps,
        }
        handler = dispatch.get(name)
        if not handler:
            raise ValueError(f"Unknown tool: '{name}'")
        return await handler(args)

    async def _tool_search_jobs(self, args: dict) -> dict:
        skills: list[str] = args.get("skills", [])
        location: str | None = args.get("location")
        experience_level: str | None = args.get("experience_level")
        limit: int = min(int(args.get("limit", 5)), 20)

        q = self._db.query(Job)
        if location:
            q = q.filter(Job.location.ilike(f"%{location}%"))
        if experience_level:
            q = q.filter(Job.experience_level == experience_level.lower())
        if skills:
            from sqlalchemy import or_
            for skill in skills[:5]:
                q = q.filter(
                    or_(
                        Job.required_skills_json.ilike(f"%{skill}%"),
                        Job.preferred_skills_json.ilike(f"%{skill}%"),
                    )
                )

        jobs = q.limit(limit).all()
        return {
            "count": len(jobs),
            "jobs": [
                {
                    "id": j.id,
                    "title": j.title,
                    "company": j.company,
                    "location": j.location,
                    "experience_level": j.experience_level,
                    "employment_type": j.employment_type,
                    "required_skills": json.loads(j.required_skills_json or "[]")[:6],
                }
                for j in jobs
            ],
        }

    async def _tool_analyze_resume(self, args: dict) -> dict:
        candidate_id = int(args.get("candidate_id", 0))
        from app.models.resume import Resume
        from app.models.skill import Skill
        from app.schemas.resume import ParsedResume

        candidate = self._db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            return {"error": f"Candidate {candidate_id} not found."}

        resume = (
            self._db.query(Resume)
            .filter(Resume.candidate_id == candidate_id)
            .order_by(Resume.created_at.desc())
            .first()
        )
        skills = self._db.query(Skill).filter(Skill.candidate_id == candidate_id).all()

        profile_data: dict[str, Any] = {
            "candidate_id": candidate_id,
            "full_name": candidate.full_name,
            "total_skills": len(skills),
            "skills": [s.skill_name for s in skills[:20]],
        }

        if resume and resume.parsed_data_json:
            try:
                parsed = ParsedResume.model_validate_json(resume.parsed_data_json)
                profile_data["summary"] = parsed.summary
                profile_data["experience_count"] = len(parsed.experience)
                profile_data["project_count"] = len(parsed.projects)
                profile_data["education"] = [
                    f"{e.degree} at {e.institution}" for e in parsed.education[:2] if e.institution
                ]
            except Exception:
                pass

        return profile_data

    async def _tool_compare(self, args: dict) -> dict:
        candidate_id = int(args.get("candidate_id", 0))
        job_id = int(args.get("job_id", 0))
        svc = RecommendationService(self._db)
        try:
            result = await svc.analyze_single_match(candidate_id, job_id)
            return {
                "job_title": result.job_title,
                "company": result.company,
                "final_score": result.score_breakdown.final_score,
                "semantic_score": result.score_breakdown.semantic_score,
                "matched_skills": result.matched_skills[:10],
                "missing_skills": result.missing_skills[:10],
                "summary": result.summary,
            }
        except (ValueError, AttributeError) as exc:
            return {"error": str(exc)}

    async def _tool_skill_gaps(self, args: dict) -> dict:
        candidate_id = int(args.get("candidate_id", 0))
        job_id = int(args.get("job_id", 0))
        svc = RecommendationService(self._db)
        try:
            result = await svc.analyze_single_match(candidate_id, job_id, gap_only=True)
            return {
                "job_title": result.job_title,
                "matched_required": result.matched_required_skills,
                "missing_required": result.missing_required_skills,
                "coverage_percent": result.coverage_percent,
                "learning_suggestions": result.learning_suggestions[:5],
            }
        except (ValueError, AttributeError) as exc:
            return {"error": str(exc)}

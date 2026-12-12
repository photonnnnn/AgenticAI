"""Three-agent trip planner (Planner -> Reviewer -> Refiner). Logic ported from the notebook."""
import json
import os
from typing import List

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Same model id as the notebook; override with the MODEL_ID env var / secret if needed.
MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")


class TripRequest(BaseModel):
    current_location: str = Field(default="Bengaluru")
    destination: str
    days: int = Field(ge=1, le=14)
    budget_inr: int = Field(gt=0)
    interests: List[str]
    max_daily_active_hours: float = Field(default=8.5, ge=3.0, le=16.0)


class DayPlan(BaseModel):
    day: int
    theme: str
    stay_item: str
    stay_cost_inr: int
    transit_item: str
    transit_cost_inr: int
    food_item: str
    food_cost_inr: int
    activities: List[str]
    activity_cost_inr: int
    estimated_active_hours: float


class ItineraryPlan(BaseModel):
    current_location: str
    destination: str
    days: int
    day_plans: List[DayPlan]
    summary_note: str


class CritiqueReport(BaseModel):
    passed: bool
    computed_total_inr: int
    budget_variance_inr: int
    issues: List[str]
    refinement_instructions: List[str]


class DynamicTripSpecs(BaseModel):
    current_location: str
    destination: str
    days: int
    budget_inr: int
    interests: List[str]
    max_daily_active_hours: float = 8.5


def make_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def _generate(client, prompt: str, schema, temperature: float):
    res = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=temperature,
        ),
    )
    return schema.model_validate_json(res.text)


def compute_total_cost(plan: ItineraryPlan) -> int:
    return sum(
        d.stay_cost_inr + d.transit_cost_inr + d.food_cost_inr + d.activity_cost_inr
        for d in plan.day_plans
    )


def deterministic_checks(req: TripRequest, plan: ItineraryPlan) -> List[str]:
    issues = []
    total = compute_total_cost(plan)
    if len(plan.day_plans) != req.days:
        issues.append(f"Day count mismatch: expected {req.days} days, got {len(plan.day_plans)}.")
    if total > req.budget_inr:
        issues.append(
            f"Budget exceeded: estimated ₹{total} vs budget ₹{req.budget_inr} (over by ₹{total - req.budget_inr})."
        )
    for d in plan.day_plans:
        if d.estimated_active_hours > req.max_daily_active_hours:
            issues.append(f"Day {d.day} overpaced: {d.estimated_active_hours}h > max {req.max_daily_active_hours}h.")
        if not d.activities:
            issues.append(f"Day {d.day} has no activities listed.")
    return issues


def extract_trip_specs(client, text: str) -> DynamicTripSpecs:
    prompt = f"""
Analyze the user's travel request: "{text}"
Extract and determine logical parameters:
- If they specify an origin, use it; otherwise infer a reasonable default starting point (default Bengaluru).
- Determine an optimal specific destination fitting their vibe.
- Select a practical duration (number of days) matching their description.
- Estimate a realistic total budget in INR.
- Identify 3 core interests.
"""
    return _generate(client, prompt, DynamicTripSpecs, 0.3)


def planner_agent(client, req: TripRequest) -> ItineraryPlan:
    prompt = f"""
You are Agent 1: Travel Planner.
Create a highly realistic and practical {req.days}-day itinerary from {req.current_location} to {req.destination}.
Constraints:
- Current Location (Origin): {req.current_location}
- Destination: {req.destination}
- Days: {req.days}
- Budget cap: ₹{req.budget_inr} total across all days
- Interests: {', '.join(req.interests)}
- Max daily active hours: {req.max_daily_active_hours}

Generate realistic local hotels, transit options, restaurants, and activities with reasonable estimates in INR. Keep daily active hours within the limit, distribute costs sensibly to stay within the budget, and match user interests.
"""
    return _generate(client, prompt, ItineraryPlan, 0.7)


def reviewer_agent(client, req: TripRequest, plan: ItineraryPlan) -> CritiqueReport:
    total_cost = compute_total_cost(plan)
    hard_issues = deterministic_checks(req, plan)
    prompt = f"""
You are Agent 2: Travel Reviewer.
Audit this itinerary strictly against the user's constraints.

User Request:
{req.model_dump_json()}

Exact Python-computed total cost: ₹{total_cost} (Budget variance: ₹{total_cost - req.budget_inr})
Deterministic rule violations: {json.dumps(hard_issues)}

Itinerary to review:
{plan.model_dump_json(indent=2)}

Check:
1. Is total cost <= ₹{req.budget_inr}?
2. Are all user interests ({', '.join(req.interests)}) meaningfully represented?
3. Is daily pacing (<= {req.max_daily_active_hours}h) and day-to-day variety realistic?
4. Is the itinerary tailored for a traveler coming from {req.current_location}?
List concrete issues and actionable refinement_instructions. Set passed=false if any issue exists.
"""
    llm = _generate(client, prompt, CritiqueReport, 0.1)
    merged = list(dict.fromkeys(hard_issues + llm.issues))
    return CritiqueReport(
        passed=(len(merged) == 0) and llm.passed,
        computed_total_inr=total_cost,
        budget_variance_inr=total_cost - req.budget_inr,
        issues=merged,
        refinement_instructions=llm.refinement_instructions,
    )


def refiner_agent(client, req: TripRequest, plan: ItineraryPlan, critique: CritiqueReport) -> ItineraryPlan:
    prompt = f"""
You are Agent 3: Travel Refiner (Reflection Specialist).
Revise the current itinerary to fix every issue identified by the Reviewer while keeping the trip cohesive and realistic.

User Constraints:
- Current Location (Origin): {req.current_location}
- Destination: {req.destination}
- Days: {req.days}
- Target Budget: ₹{req.budget_inr} (Current total: ₹{critique.computed_total_inr})
- Interests: {', '.join(req.interests)}
- Max daily active hours: {req.max_daily_active_hours}

Current Itinerary:
{plan.model_dump_json(indent=2)}

Issues Found:
{json.dumps(critique.issues, indent=2)}

Refinement Instructions:
{json.dumps(critique.refinement_instructions, indent=2)}
"""
    return _generate(client, prompt, ItineraryPlan, 0.3)


def run_three_agent_planner(client, req: TripRequest, max_cycles: int = 3, on_step=None) -> dict:
    """on_step(message) is called so the UI can show live progress."""
    say = on_step or (lambda m: None)
    say("Agent 1 · Planner is drafting your itinerary…")
    plan = planner_agent(client, req)
    history = []
    for cycle in range(1, max_cycles + 1):
        say(f"Agent 2 · Reviewer is auditing (round {cycle})…")
        critique = reviewer_agent(client, req, plan)
        history.append({
            "cycle": cycle,
            "total_cost_inr": critique.computed_total_inr,
            "passed": critique.passed,
            "issues": critique.issues,
        })
        if critique.passed:
            break
        if cycle < max_cycles:
            say(f"Agent 3 · Refiner is fixing {len(critique.issues)} issue(s)…")
            plan = refiner_agent(client, req, plan, critique)
    final_cost = compute_total_cost(plan)
    return {
        "request": req.model_dump(),
        "final_total_cost_inr": final_cost,
        "within_budget": final_cost <= req.budget_inr,
        "cycles_used": len(history),
        "final_plan": plan.model_dump(),
        "history": history,
    }

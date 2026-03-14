"""
Module 8 — AI Migration Assistant
Answers questions using system data via Google Gemini API.
"""

import os
from typing import Optional
import pandas as pd
import google.generativeai as genai

from agents.risk_analysis import calculate_risk_scores
from agents.migration_planner import get_migration_order, format_migration_plan
from simulation.migration_simulator import compare_strategies, get_recommended_plan
from agents.service_discovery import discover_dependencies, format_dependency_output
from cost.cost_estimator import estimate_cloud_cost, get_total_estimated_cost


def get_gemini_api_key() -> Optional[str]:
    """Retrieve the Gemini API key from the local file."""
    # Find the project root relative to this file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    key_path = os.path.join(project_root, "gemini_api_key.txt")
    
    if os.path.exists(key_path):
        with open(key_path, "r") as f:
            key = f.read().strip()
            if key:
                return key
    return None


def get_context_data() -> dict:
    """Load all context data for the assistant."""
    risk_df = calculate_risk_scores()
    plan = get_migration_order(risk_df=risk_df)
    sims = compare_strategies()
    recommended = get_recommended_plan(sims)
    deps = discover_dependencies()
    cost_df = estimate_cloud_cost()
    total_cost = get_total_estimated_cost(cost_df)
    
    highest_risk = risk_df.iloc[0] if len(risk_df) > 0 else None
    first_migrate = plan[0]["service"] if plan else None
    
    return {
        "risk_df": risk_df,
        "migration_plan": plan,
        "simulations": sims,
        "recommended_plan": recommended,
        "dependencies": deps,
        "cost_df": cost_df,
        "total_cost": total_cost,
        "highest_risk_service": highest_risk["service"] if highest_risk is not None else None,
        "highest_risk_score": highest_risk["risk_score"] if highest_risk is not None else 0,
        "first_to_migrate": first_migrate,
        "safest_strategy": recommended["strategy"],
        "safest_downtime": recommended["downtime_pct"],
        "safest_risk": recommended["risk_level"],
    }


def answer_question(question: str, context: dict = None) -> str:
    """
    Answer user questions using system data and the Gemini API.
    """
    if context is None:
        context = get_context_data()
        
    api_key = get_gemini_api_key()
    if not api_key:
        return (
            "⚠️ **API Key Missing:** I could not find a Google Gemini API key. "
            "Please paste your API key into the `gemini_api_key.txt` file in the project root "
            "so I can answer your questions intelligently."
        )
        
    try:
        genai.configure(api_key=api_key)
        
        # Dynamically find an available model that supports generateContent
        available_models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                # Prioritize gemini-1.5-flash if available, otherwise fallback
                if 'gemini-1.5-flash' in m.name:
                    available_models.insert(0, m.name)
                elif 'gemini-1.5-pro' in m.name or 'gemini-pro' in m.name:
                    available_models.append(m.name)
                else:
                    available_models.append(m.name)
                    
        if not available_models:
            return "⚠️ **Error:** No compatible generative models found for this API key. Make sure your API key has generative permissions."
            
        selected_model = available_models[0]
        # Remove 'models/' prefix if present
        if selected_model.startswith('models/'):
            selected_model = selected_model.replace('models/', '')
            
        model = genai.GenerativeModel(selected_model)
        
        # Build a prompt that includes the context data and the user's question
        prompt = (
            "You are an AI Cloud Migration Copilot assisting an enterprise with their cloud migration strategy. "
            "Answer the user's question based on the provided system data below. Keep your answer concise, "
            "professional, and directly address the user's inquiry.\n\n"
            "--- SYSTEM DATA CONTEXT ---\n"
            f"Recommended Migration First Service: {context['first_to_migrate']}\n"
            f"Highest Risk Service: {context['highest_risk_service']} (Risk Score: {context['highest_risk_score']})\n"
            f"Safest Migration Strategy: {context['safest_strategy']} (Downtime: {context['safest_downtime']}%, Risk: {context['safest_risk']})\n"
            f"Estimated Monthly Cloud Cost: ${context['total_cost']:.2f}\n"
            "Top Cost Services: " + ", ".join(context['cost_df'].head(5)["service"].tolist()) + "\n"
            "\n"
            "Migration Plan Overview:\n"
            f"{format_migration_plan(context['migration_plan'][:10])}\n"
            "\n"
            "Key Dependencies:\n"
            f"{format_dependency_output(context['dependencies'][:10])}\n"
            "---------------------------\n\n"
            f"User Question: {question}\n\n"
            "Answer:"
        )
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"⚠️ **Error querying Gemini API:** {str(e)}\n\nPlease ensure your API key is valid."


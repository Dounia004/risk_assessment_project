"""
Risk Analysis Agent Module
Uses OpenRouter (NVIDIA Nemotron) for agentic risk assessment.
Implements iterative RAG workflow: Thought → Search → Update → Finalize.
Local embeddings via sentence-transformers in rag_engine.py.
"""

import os
import json
import re
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

from rag_engine import RAGEngine
from utils import log_agent_action

# Load environment variables
load_dotenv()


class RiskAnalysisAgent:

    def __init__(self, rag_engine: RAGEngine, max_iterations: int = 5):
        self.rag_engine = rag_engine
        self.max_iterations = max_iterations

        # Validate API key
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("❌ OPENROUTER_API_KEY not found in .env file")

        # OpenRouter client (OpenAI-compatible)
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        self.model_name = "nvidia/nemotron-nano-12b-v2-vl:free"

        # System instruction injected as system message
        self.system_instruction = """
You are a Senior Project Risk Manager. You analyze project documentation
and identify risks only when supported by explicit evidence.

Categories:
- timeline
- scope
- technical
- resource

Rules:
- No speculation
- Every risk MUST cite evidence from the documents
- Be analytical and skeptical
"""

        # Agent memory
        self.search_history = []
        self.context_history = []
        self.risk_register = []

        print("✅ Risk Analysis Agent initialized (NVIDIA Nemotron via OpenRouter)")

    # --------------------------------------------------------------
    # ROBUST JSON PARSING
    # --------------------------------------------------------------

    def _extract_json(self, text: str, fallback: Any = None) -> Any:
        """
        Robust JSON extraction that handles various malformed responses.
        
        Args:
            text: Raw text from the model
            fallback: Default value to return if all parsing fails
            
        Returns:
            Parsed JSON object or fallback value
        """
        log_agent_action(f"🔍 Raw model output (first 200 chars): {text[:200]}")
        
        # Attempt 1: Direct JSON parsing
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            log_agent_action("⚠️ Direct JSON parsing failed, trying extraction...")
        
        # Attempt 2: Extract JSON from markdown code blocks
        try:
            # Match ```json ... ``` or ``` ... ```
            json_block_pattern = r'```(?:json)?\s*\n?(.*?)\n?```'
            matches = re.findall(json_block_pattern, text, re.DOTALL)
            
            if matches:
                for match in matches:
                    try:
                        return json.loads(match.strip())
                    except json.JSONDecodeError:
                        continue
                        
            log_agent_action("⚠️ No valid JSON in code blocks, trying inline extraction...")
        except Exception as e:
            log_agent_action(f"⚠️ Regex extraction failed: {e}")
        
        # Attempt 3: Find JSON-like content (curly braces or square brackets)
        try:
            # Try to find content between { } or [ ]
            bracket_patterns = [
                r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',  # Nested objects
                r'\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]'  # Nested arrays
            ]
            
            for pattern in bracket_patterns:
                matches = re.findall(pattern, text, re.DOTALL)
                if matches:
                    # Try the longest match first
                    for match in sorted(matches, key=len, reverse=True):
                        try:
                            return json.loads(match.strip())
                        except json.JSONDecodeError:
                            continue
                            
            log_agent_action("⚠️ Inline JSON extraction failed, trying cleanup...")
        except Exception as e:
            log_agent_action(f"⚠️ Bracket extraction failed: {e}")
        
        # Attempt 4: Clean and retry
        try:
            # Remove common issues
            cleaned = text.strip()
            
            # Remove leading/trailing non-JSON content
            if '{' in cleaned or '[' in cleaned:
                # Find first { or [
                start_brace = cleaned.find('{')
                start_bracket = cleaned.find('[')
                
                start = -1
                if start_brace != -1 and start_bracket != -1:
                    start = min(start_brace, start_bracket)
                elif start_brace != -1:
                    start = start_brace
                elif start_bracket != -1:
                    start = start_bracket
                
                if start != -1:
                    cleaned = cleaned[start:]
                    
                    # Find matching closing brace/bracket
                    if cleaned[0] == '{':
                        end = cleaned.rfind('}')
                        if end != -1:
                            cleaned = cleaned[:end+1]
                    elif cleaned[0] == '[':
                        end = cleaned.rfind(']')
                        if end != -1:
                            cleaned = cleaned[:end+1]
                    
                    return json.loads(cleaned)
                    
        except Exception as e:
            log_agent_action(f"⚠️ Cleanup parsing failed: {e}")
        
        # All attempts failed
        log_agent_action(f"❌ All JSON parsing attempts failed. Using fallback: {fallback}")
        return fallback

    # --------------------------------------------------------------
    # MAIN AGENT WORKFLOW
    # --------------------------------------------------------------

    def analyze_project(self, progress_callback=None) -> List[Dict]:

        log_agent_action("Starting project risk analysis")
        self._log_progress("🔍 Retrieving project overview...", progress_callback)

        initial = self.rag_engine.search(
            "project plan timeline scope risks issues",
            n_results=5
        )

        if not initial:
            return []

        context_text = self._format_context(initial)
        self.context_history.append({"query": "initial", "results": initial})

        # Iterative agent loop
        for i in range(1, self.max_iterations + 1):
            self._log_progress(f"🤔 Iteration {i}/{self.max_iterations}", progress_callback)

            action = self._agent_think(context_text, i)

            if action["action_type"] == "finalize":
                break

            if action["action_type"] == "search":
                query = action.get("query", "")
                if query:
                    self._log_progress(f"🔎 Searching: {query}", progress_callback)
                    results = self.rag_engine.search(query, n_results=5)

                    if results:
                        self.search_history.append(query)
                        self.context_history.append({"query": query, "results": results})
                        context_text += "\n\n" + self._format_context(results)

            if action["action_type"] == "add_risk":
                risk = action.get("risk")
                if risk:
                    self.risk_register.append(risk)

        # Final structured extraction
        self._log_progress("📊 Extracting final structured risks...", progress_callback)
        return self._extract_final_risks(context_text)

    # --------------------------------------------------------------
    # THINKING / DECISION STEP
    # --------------------------------------------------------------

    def _agent_think(self, context: str, iteration: int) -> Dict:

        user_prompt = f"""
ITERATION {iteration}

You must choose ONE action:
- 'search' when more evidence is required
- 'finalize' when enough evidence exists

PREVIOUS SEARCHES: {', '.join(self.search_history) if self.search_history else 'None'}

Rules:
- Strict JSON only
- No explanations outside JSON
- If iteration >= 3, prefer finalize

CONTEXT:
{context[:6000]}

Respond in JSON ONLY. Format:
{{"action_type": "search", "query": "your search query"}}
OR
{{"action_type": "finalize"}}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": self.system_instruction},
                    {"role": "user", "content": user_prompt}
                ]
            )

            text = response.choices[0].message.content.strip()
            
            # Use robust JSON extraction
            data = self._extract_json(
                text, 
                fallback={"action_type": "finalize", "reasoning": "json_parse_error"}
            )
            
            # Validate required fields
            if not isinstance(data, dict) or "action_type" not in data:
                log_agent_action("⚠️ Invalid action format, defaulting to finalize")
                return {"action_type": "finalize", "reasoning": "invalid_format"}
            
            log_agent_action(f"Agent action: {data['action_type']}")
            return data

        except Exception as e:
            log_agent_action(f"❌ Reasoning error: {str(e)} — default finalize")
            return {"action_type": "finalize", "reasoning": "error"}

    # --------------------------------------------------------------
    # FINAL EXTRACTION
    # --------------------------------------------------------------

    def _extract_final_risks(self, context: str) -> List[Dict]:

        user_prompt = f"""
Extract ALL risks you can identify from the provided project context.

FORMAT (JSON array only):

[
  {{
    "risk_type": "timeline|scope|technical|resource",
    "severity": "high|medium|low",
    "description": "...",
    "evidence": "...",
    "source": "filename"
  }}
]

Rules:
- Include only evidence-backed risks.
- Strict JSON ONLY.
- No commentary.

CONTEXT:
{context[:8000]}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": self.system_instruction},
                    {"role": "user", "content": user_prompt}
                ]
            )

            text = response.choices[0].message.content.strip()
            
            # Use robust JSON extraction
            risks = self._extract_json(text, fallback=[])
            
            # Validate that we got a list
            if not isinstance(risks, list):
                log_agent_action("⚠️ Extracted data is not a list, attempting to wrap...")
                # Maybe it returned a single risk object
                if isinstance(risks, dict):
                    risks = [risks]
                else:
                    log_agent_action("❌ Could not convert to list")
                    return []

            log_agent_action(f"Extracted {len(risks)} risks")
            return risks

        except Exception as e:
            log_agent_action(f"❌ Extraction error: {str(e)}")
            return []

    # --------------------------------------------------------------
    # UTILITIES
    # --------------------------------------------------------------

    def _format_context(self, results: List[Dict]) -> str:
        return "\n---\n".join(
            f"[Source: {r['metadata']['filename']}]\n{r['content']}"
            for r in results
        )

    def _log_progress(self, msg, cb=None):
        log_agent_action(msg)
        if cb:
            cb(msg)

    def export_risk_register(self, filepath="risk_register.json"):
        with open(filepath, "w") as f:
            json.dump(self.risk_register, f, indent=2)
        print(f"✅ Risk register exported to {filepath}")


# Standalone test
if __name__ == "__main__":
    print("🧪 Testing Risk Analysis Agent...\n")

    from loader import DocumentLoader

    loader = DocumentLoader()
    docs = loader.load_all_documents()

    rag = RAGEngine()
    if rag.get_collection_stats()["total_chunks"] == 0:
        rag.index_documents(docs)

    agent = RiskAnalysisAgent(rag)
    risks = agent.analyze_project()

    print("\n=== RISK REGISTER ===")
    for r in risks:
        print(r)

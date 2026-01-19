"""
Utility functions for the AI Risk Assessment Agent
"""

import os
from typing import Dict, List
from datetime import datetime


def validate_environment() -> bool:
    """
    Validate that all required environment variables are set
    
    Returns:
        True if valid, False otherwise
    """
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ["OPENROUTER_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("💡 Please set them in your .env file")
        return False
    
    print("✅ Environment variables validated")
    return True


def format_risk_severity(severity: str) -> str:
    """
    Format severity level with color emoji
    
    Args:
        severity: 'low', 'medium', or 'high'
        
    Returns:
        Formatted severity string
    """
    severity_map = {
        "low": "🟢 Low",
        "medium": "🟡 Medium",
        "high": "🔴 High"
    }
    return severity_map.get(severity.lower(), "⚪ Unknown")


def format_risk_type(risk_type: str) -> str:
    """
    Format risk type with emoji
    
    Args:
        risk_type: 'timeline', 'scope', or 'technical'
        
    Returns:
        Formatted risk type string
    """
    type_map = {
        "timeline": "⏰ Timeline",
        "scope": "🎯 Scope",
        "technical": "⚙️ Technical"
    }
    return type_map.get(risk_type.lower(), "❓ Unknown")


def log_agent_action(action: str, details: str = ""):
    """
    Log agent actions with timestamp
    
    Args:
        action: Action description
        details: Additional details
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    log_message = f"[{timestamp}] {action}"
    if details:
        log_message += f" - {details}"
    print(log_message)
    return log_message


def calculate_risk_stats(risks: List[Dict]) -> Dict[str, int]:
    """
    Calculate statistics from risk register
    
    Args:
        risks: List of risk dictionaries
        
    Returns:
        Dictionary with counts by severity
    """
    stats = {
        "total": len(risks),
        "high": 0,
        "medium": 0,
        "low": 0
    }
    
    for risk in risks:
        severity = risk.get("severity", "").lower()
        if severity in stats:
            stats[severity] += 1
    
    return stats


def create_evidence_summary(evidence_list: List[Dict]) -> str:
    """
    Create a formatted summary of evidence citations
    
    Args:
        evidence_list: List of evidence dictionaries
        
    Returns:
        Formatted evidence summary
    """
    if not evidence_list:
        return "No evidence available"
    
    summary = []
    for i, evidence in enumerate(evidence_list, 1):
        filename = evidence.get("filename", "Unknown")
        content = evidence.get("content", "")[:100] + "..."
        summary.append(f"{i}. {filename}: {content}")
    
    return "\n".join(summary)


def ensure_data_directory(data_dir: str = "data") -> bool:
    """
    Ensure the data directory exists
    
    Args:
        data_dir: Path to data directory
        
    Returns:
        True if directory exists or was created
    """
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"✅ Created data directory: {data_dir}")
        return True
    return os.path.isdir(data_dir)


if __name__ == "__main__":
    # Test utilities
    print("🧪 Testing utilities...\n")
    
    print(format_risk_severity("high"))
    print(format_risk_type("timeline"))
    
    log_agent_action("Test action", "Testing utilities")
    
    test_risks = [
        {"severity": "high"},
        {"severity": "medium"},
        {"severity": "low"},
        {"severity": "high"}
    ]
    stats = calculate_risk_stats(test_risks)
    print(f"\n📊 Stats: {stats}")

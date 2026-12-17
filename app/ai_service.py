"""
AI Service module integrating Google Gemini API with fallback mechanisms when API key is unconfigured.
Provides ticket summarization, classification explanation, professional employee response generation, and troubleshooting guides.
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()


def get_gemini_api_key() -> Optional[str]:
    """Retrieve Gemini API key from environment."""
    key = os.getenv("GEMINI_API_KEY")
    if key and key.strip() and key != "your_gemini_api_key_here":
        return key.strip()
    return None


def is_gemini_available() -> bool:
    """Check if Gemini API key is configured."""
    return get_gemini_api_key() is not None


def _call_gemini(prompt: str) -> Optional[str]:
    """Call Google Gemini API using official Google Python SDK with error handling."""
    api_key = get_gemini_api_key()
    if not api_key:
        return None

    try:
        # Try google.genai SDK first
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        if response and hasattr(response, "text") and response.text:
            return response.text.strip()
    except Exception as e1:
        try:
            # Fallback to google.generativeai if available
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(prompt)
            if response and hasattr(response, "text") and response.text:
                return response.text.strip()
        except Exception as e2:
            print(f"Gemini API Call failed: {e1} | {e2}")
            return None
    return None


def summarize_ticket(title: str, description: str) -> str:
    """Generate concise executive summary of an IT support ticket."""
    prompt = f"""
You are an IT Helpdesk Operations Lead. Provide a 2-3 sentence executive summary of the following IT support ticket.
Focus strictly on technical symptoms and impact. Do not invent details not present in the text.

Title: {title}
Description: {description}
"""
    result = _call_gemini(prompt)
    if result:
        return result

    # Local Fallback Summary
    return f"Incident regarding '{title}'. Reported symptom: {description[:120]}... Immediate investigation required by IT Support."


def explain_classification(title: str, description: str, category: str, priority: str, reason: str = "") -> str:
    """Generate plain-English explanation of ML category classification & priority assignment."""
    prompt = f"""
You are an IT Incident Management Analyst. Explain why the following IT ticket was categorized as '{category}' and assigned '{priority}' priority.

Ticket Title: {title}
Description: {description}
Rule Reason: {reason}

Provide a clear, 2-bullet technical justification explaining the categorization logic.
"""
    result = _call_gemini(prompt)
    if result:
        return result

    # Local Fallback Explanation
    return (
        f"• **Category ({category})**: Text contains technical keywords related to {category.lower()} infrastructure.\n"
        f"• **Priority ({priority})**: {reason or 'Assigned according to impact on employee operations.'}"
    )


def generate_employee_response(
    employee_name: str,
    title: str,
    description: str,
    category: str,
    priority: str,
    suggested_resolution: str = ""
) -> str:
    """
    Generate professional initial response email/acknowledgment to the employee.
    Important: Does NOT claim actions were completed or make unauthorized promises.
    """
    prompt = f"""
You are an IT Support Analyst writing an initial acknowledgment email to employee {employee_name}.

Ticket Title: {title}
Category: {category}
Priority: {priority}
Suggested KB Solution: {suggested_resolution}

Requirements:
- Professional, empathetic, clear tone.
- Acknowledge ticket reception and state assigned priority ({priority}).
- Share initial troubleshooting steps from KB if available.
- DO NOT promise specific resolution timestamps, refunds, or unauthorized system access.
- Keep under 150 words.
"""
    result = _call_gemini(prompt)
    if result:
        return result

    # Local Fallback Response
    salutation_name = employee_name.split()[0] if employee_name else "Employee"
    return f"""Dear {salutation_name},

Thank you for contacting the IT Support Desk. We have received your incident ticket regarding "{title}" (Priority: {priority}).

Our engineering team has been notified and is currently investigating the issue. 

Initial Recommended Troubleshooting Steps:
{suggested_resolution or "Please ensure your device is connected to the corporate network and attempt restarting the application."}

If you have urgent updates, please reply directly to this ticket.

Best regards,
Enterprise IT Helpdesk Team"""


def suggest_troubleshooting_steps(title: str, description: str, category: str) -> str:
    """Generate detailed step-by-step technical troubleshooting procedure for support staff."""
    prompt = f"""
You are a Senior Systems Engineer. Provide a 4-step technical troubleshooting checklist for support staff addressing this issue.

Category: {category}
Title: {title}
Description: {description}

Formatting: Numbered list 1-4 with concise technical commands or diagnostic checks.
"""
    result = _call_gemini(prompt)
    if result:
        return result

    # Local Fallback Technical Steps
    return (
        f"1. **Diagnostic Check**: Verify event logs and connection status for {category} service.\n"
        f"2. **Network/Access Verification**: Confirm Active Directory permissions and network firewall rules.\n"
        f"3. **Service Reset**: Restart local service daemon or flush configuration cache.\n"
        f"4. **Verification**: Confirm resolution with employee and document root cause in incident log."
    )

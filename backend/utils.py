import requests
import logging
from typing import Optional
from config import OLLAMA_ENABLED, OLLAMA_MODEL, OLLAMA_URL, RESPONSE_TIME_TARGET

logger = logging.getLogger(__name__)

def rephrase_with_ollama(answer: str, question: str) -> str:
    """
    Rephrase answer using Ollama/Mistral for more conversational tone.
    Falls back to original answer if Ollama is unavailable.
    """
    if not OLLAMA_ENABLED:
        return answer
    
    try:
        prompt = f"""You are a helpful college chatbot assistant. A student asked: "{question}"

The verified answer is: {answer}

Please rephrase this answer in a friendly, conversational tone while keeping all the facts exactly the same. Do not add any new information or make assumptions. Keep it concise and clear."""

        response = requests.post(
            f'{OLLAMA_URL}/api/generate',
            json={
                'model': OLLAMA_MODEL,
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.3,  # Low temperature for factual responses
                    'num_predict': 300   # Limit response length
                }
            },
            timeout=RESPONSE_TIME_TARGET
        )
        
        if response.status_code == 200:
            result = response.json()
            rephrased = result.get('response', '').strip()
            if rephrased:
                logger.info("Answer rephrased successfully with Ollama")
                return rephrased
        
    except requests.exceptions.Timeout:
        logger.warning("Ollama request timed out, using original answer")
    except requests.exceptions.RequestException as e:
        logger.warning(f"Ollama request failed: {e}, using original answer")
    except Exception as e:
        logger.error(f"Unexpected error in Ollama rephrasing: {e}")
    
    # Fallback to original answer
    return answer

def format_fallback_message() -> str:
    """Return fallback message when no match is found"""
    return ("I couldn't find a specific answer to your question in my knowledge base. "
            "Please try rephrasing your question or contact your department's faculty directly. "
            "Your question has been logged and will be reviewed by an administrator.")

def validate_email(email: str) -> bool:
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> tuple[bool, str]:
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, ""


try:
    import google.generativeai as genai  # type: ignore
except Exception:
    genai = None
import asyncio
import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self, api_key: str, model_name: Optional[str] = None):
        """Initialize Gemini client with API key and model name"""
        self.api_key = api_key
        # If google.generativeai is available, configure it; otherwise operate in stub mode
        if genai is not None:
            try:
                genai.configure(api_key=api_key)
            except Exception:
                pass
        
        # Try to list available models for debugging
        try:
            models = list(genai.list_models())
            logger.info(f"Available models: {[model.name for model in models]}")
        except Exception as e:
            logger.warning(f"Could not list models: {e}")
        
        # If genai isn't available, operate in stub mode that returns canned responses
        if genai is None:
            logger.warning("google.generativeai not available — GeminiClient operating in stub mode.")
            self.model = None
            return

        # Default to a supported, generally available text model
        preferred = model_name or 'gemini-2.5-flash'
        try:
            self.model = genai.GenerativeModel(preferred)
            logger.info(f"Successfully initialized with model: {preferred}")
        except Exception as e:
            logger.warning(f"Failed to initialize with {preferred}: {e}")
            # Fallback to a safe, generally available text model
            try:
                self.model = genai.GenerativeModel('gemini-2.0-flash')
                logger.info("Successfully initialized with fallback model: gemini-2.0-flash")
            except Exception as fallback_e:
                logger.error(f"Failed to initialize with fallback model: {fallback_e}")
                raise fallback_e
    
    async def generate_financial_insight(
        self, 
        user_message: str, 
        financial_data: Dict[str, Any]
    ) -> str:
        """Generate financial insights using Gemini"""
        try:
            logger.info(f"Generating financial insight for message: {user_message}")
            logger.info(f"Financial data keys: {list(financial_data.keys()) if financial_data else 'None'}")
            logger.info(f"Financial data summary: {json.dumps(financial_data, indent=2, default=str)[:500]}...")
            
            prompt = f"""
            You are an expert AI financial advisor. Analyze the data and answer clearly.
            
            User Question:
            {user_message}
            
            Data Summary (JSON):
            {json.dumps(financial_data, indent=2)}
            
            Respond in this structured format:
            - Title: <short title>
            - Key figures: <bullet list with currency symbols>
            - Insights: <2-4 concise bullet points>
            - Recommendations: <prioritized bullet list>
            - Next steps: <1-2 bullets>
            """
            
            # If operating in stub mode, return a simple canned reply
            if genai is None or self.model is None:
                return (
                    "[stubbed AI reply] Based on the provided financial data, I recommend reviewing recurring "
                    "expenses and increasing emergency savings. For more detailed advice, enable a real AI key."
                )

            response = await self._async_generate_content(prompt)
            return response
            
        except Exception as e:
            logger.error(f"Error generating financial insight: {str(e)}")
            return "I apologize, but I'm having trouble analyzing your financial data right now."
    
    async def _async_generate_content(self, prompt: str) -> str:
        """Generate content asynchronously using Gemini"""
        try:
            loop = asyncio.get_event_loop()
            def _call():
                try:
                    return self.model.generate_content(prompt)
                except Exception:
                    # Fallback once with a safer model
                    fallback = genai.GenerativeModel('gemini-2.0-flash')
                    return fallback.generate_content(prompt)
            response = await loop.run_in_executor(None, _call)
            return response.text
        except Exception as e:
            logger.error(f"Error in Gemini content generation: {str(e)}")
            raise e

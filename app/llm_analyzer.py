"""
LLM-based network quality analyzer.
Uses AI to analyze performance and recommend actions.
"""
import json
import logging
from dataclasses import dataclass
from typing import Literal, Optional
import openai
from anthropic import Anthropic
from groq import Groq

logger = logging.getLogger(__name__)

Quality = Literal["good", "average", "poor"]
Action = Literal["monitor", "optimize", "alert"]


@dataclass
class QualityAnalysis:
    """LLM analysis result."""
    quality: Quality
    reason: str
    recommended_action: Action
    confidence: float  # 0-1


class LLMAnalyzer:
    """Analyzes network quality using LLM."""
    
    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        self.provider = provider.lower()
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        
        # Initialize client based on provider
        if self.provider == "openai":
            if base_url:
                openai.api_base = base_url
            if api_key:
                openai.api_key = api_key
        elif self.provider == "anthropic":
            self.client = Anthropic(api_key=api_key) if api_key else None
        elif self.provider == "groq":
            self.client = Groq(api_key=api_key) if api_key else None
        
        logger.info(f"LLM Analyzer initialized (provider: {provider}, model: {model})")
    
    def analyze(
        self,
        download_mbps: float,
        upload_mbps: float,
        ping_ms: float,
        trend: Optional[str] = None,
        predicted_speed: Optional[float] = None,
        risk_level: Optional[str] = None
    ) -> QualityAnalysis:
        """
        Analyze network quality using LLM.
        
        Args:
            download_mbps: Current download speed
            upload_mbps: Current upload speed
            ping_ms: Current ping latency
            trend: Optional trend information
            predicted_speed: Optional ML prediction
            risk_level: Optional ML risk classification
            
        Returns:
            QualityAnalysis with quality assessment and recommendation
        """
        try:
            # Build analysis prompt
            prompt = self._build_prompt(
                download_mbps, upload_mbps, ping_ms,
                trend, predicted_speed, risk_level
            )
            
            # Get LLM response
            if self.provider == "openai":
                response = self._analyze_openai(prompt)
            elif self.provider == "anthropic":
                response = self._analyze_anthropic(prompt)
            elif self.provider == "groq":
                response = self._analyze_groq(prompt)
            elif self.provider == "ollama":
                response = self._analyze_ollama(prompt)
            else:
                logger.error(f"Unsupported LLM provider: {self.provider}")
                return self._fallback_analysis(download_mbps, upload_mbps, ping_ms)
            
            # Parse response
            analysis = self._parse_response(response)
            
            logger.info(
                f"LLM Analysis: quality={analysis.quality}, "
                f"action={analysis.recommended_action}, reason={analysis.reason}"
            )
            
            return analysis
            
        except Exception as e:
            logger.error(f"LLM analysis failed: {e}", exc_info=True)
            return self._fallback_analysis(download_mbps, upload_mbps, ping_ms)
    
    def _build_prompt(
        self,
        download: float,
        upload: float,
        ping: float,
        trend: Optional[str],
        predicted_speed: Optional[float],
        risk_level: Optional[str]
    ) -> str:
        """Build analysis prompt for LLM."""
        prompt = f"""Analyze this home internet connection quality:

Current Metrics:
- Download Speed: {download:.2f} Mbps
- Upload Speed: {upload:.2f} Mbps
- Ping Latency: {ping:.2f} ms
"""
        
        if trend:
            prompt += f"- Trend: {trend}\n"
        if predicted_speed is not None:
            prompt += f"- Predicted Next Speed: {predicted_speed:.2f} Mbps\n"
        if risk_level:
            prompt += f"- ML Risk Level: {risk_level}\n"
        
        prompt += """
Provide your analysis in JSON format with these fields:
{
  "quality": "good" | "average" | "poor",
  "reason": "brief explanation of the quality assessment",
  "recommended_action": "monitor" | "optimize" | "alert",
  "confidence": 0.0-1.0
}

Guidelines:
- "good": stable performance, no issues
- "average": acceptable but could improve
- "poor": significant problems detected
- "monitor": continue observation
- "optimize": suggest improvements
- "alert": immediate attention needed

Respond with ONLY the JSON, no additional text.
"""
        return prompt
    
    def _analyze_openai(self, prompt: str) -> str:
        """Get analysis from OpenAI."""
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a network quality expert. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def _analyze_anthropic(self, prompt: str) -> str:
        """Get analysis from Anthropic."""
        try:
            if not self.client:
                raise ValueError("Anthropic client not initialized")
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text.strip()
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise
    
    def _analyze_groq(self, prompt: str) -> str:
        """Get analysis from Groq."""
        try:
            if not self.client:
                raise ValueError("Groq client not initialized")
            
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a network quality expert. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                temperature=0.3,
                max_tokens=300
            )
            return chat_completion.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise
    
    def _analyze_ollama(self, prompt: str) -> str:
        """Get analysis from Ollama."""
        try:
            import requests
            
            base_url = self.base_url or "http://localhost:11434"
            url = f"{base_url}/api/generate"
            
            response = requests.post(
                url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            response.raise_for_status()
            
            return response.json()["response"].strip()
        except Exception as e:
            logger.error(f"Ollama API error: {e}")
            raise
    
    def _parse_response(self, response: str) -> QualityAnalysis:
        """Parse LLM JSON response."""
        try:
            # Try to extract JSON if wrapped in code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()
            
            data = json.loads(response)
            
            return QualityAnalysis(
                quality=data["quality"],
                reason=data["reason"],
                recommended_action=data["recommended_action"],
                confidence=float(data.get("confidence", 0.8))
            )
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse LLM response: {e}")
            logger.debug(f"Response was: {response}")
            raise
    
    def _fallback_analysis(
        self,
        download: float,
        upload: float,
        ping: float
    ) -> QualityAnalysis:
        """Fallback rule-based analysis if LLM fails."""
        logger.info("Using fallback rule-based analysis")
        
        # Simple rule-based logic
        if download < 10 or ping > 200:
            quality = "poor"
            action = "alert"
            reason = "Severely degraded performance detected"
        elif download < 30 or ping > 100:
            quality = "average"
            action = "optimize"
            reason = "Performance below optimal levels"
        else:
            quality = "good"
            action = "monitor"
            reason = "Connection performing within acceptable parameters"
        
        return QualityAnalysis(
            quality=quality,
            reason=reason,
            recommended_action=action,
            confidence=0.7
        )

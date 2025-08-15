"""
AI content generation engine
"""
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from .azure_client import AzureAIClient
from .exceptions import PromptError, AIServiceError
from .prompt_builder import PromptBuilder

logger = logging.getLogger(__name__)


class ContentEngine:
    """AI-powered content generation engine"""
    
    def __init__(self):
        """Initialize content engine"""
        self.ai_client = AzureAIClient()
        self.prompt_builder = PromptBuilder()
    
    async def generate_presentation_outline(
        self, 
        topic: str, 
        audience: str = "general",
        style: str = "professional",
        slide_count: int = 5,
        context: str = ""
    ) -> Dict[str, Any]:
        """Generate presentation outline from topic"""
        try:
            # Build outline generation prompt
            messages = [
                {
                    "role": "system",
                    "content": """You are an expert presentation strategist. Create a logical presentation outline with slide titles and key points."""
                },
                {
                    "role": "user", 
                    "content": f"""
Create a {slide_count}-slide presentation outline about "{topic}" for {audience} audience in {style} style.

Context: {context}

Return JSON format:
{{
  "presentation_title": "Main Title",
  "slides": [
    {{
      "slide_number": 1,
      "slide_type": "title",
      "title": "Slide Title",
      "key_points": ["point1", "point2"],
      "notes": "Speaker notes"
    }}
  ]
}}
"""
                }
            ]
            
            response = await self.ai_client.generate_completion(messages)
            
            # Parse JSON response
            try:
                outline = json.loads(response)
                return outline
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse outline JSON: {e}")
                raise PromptError(f"Invalid JSON response: {e}")
                
        except Exception as e:
            logger.error(f"Outline generation failed: {e}")
            raise AIServiceError(f"Failed to generate outline: {e}")
    
    async def generate_slide_content(
        self,
        slide_info: Dict[str, Any],
        context: str = "",
        rag_context: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate detailed content for a single slide"""
        try:
            slide_type = slide_info.get("slide_type", "content")
            
            # Get RAG context if available
            if rag_context:
                context += "\n\nRelevant Information:\n"
                for doc in rag_context:
                    context += f"- {doc.get('content', '')}\n"
            
            # Build slide-specific prompt
            prompt_template = self.prompt_builder.get_template(slide_type)
            
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert presentation designer. Create detailed slide content in the specified JSON format."
                },
                {
                    "role": "user",
                    "content": prompt_template.format(
                        context=context,
                        topic=slide_info.get("title", ""),
                        slide_topic=slide_info.get("title", ""),
                        main_topic=slide_info.get("main_topic", ""),
                        audience=slide_info.get("audience", "general"),
                        style=slide_info.get("style", "professional"),
                        key_points=", ".join(slide_info.get("key_points", [])),
                        slide_number=slide_info.get("slide_number", 1),
                        total_slides=slide_info.get("total_slides", 5),
                        tone="professional"
                    )
                }
            ]
            
            response = await self.ai_client.generate_completion(messages)
            
            # Parse and validate JSON
            try:
                slide_content = json.loads(response)
                return slide_content
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse slide JSON: {e}")
                # Try to extract JSON from response
                return self._extract_json_from_response(response)
                
        except Exception as e:
            logger.error(f"Slide content generation failed: {e}")
            raise AIServiceError(f"Failed to generate slide content: {e}")
    
    async def generate_full_presentation(
        self,
        topic: str,
        audience: str = "general",
        style: str = "professional", 
        slide_count: int = 5,
        use_rag: bool = True
    ) -> Dict[str, Any]:
        """Generate complete presentation from topic"""
        try:
            print(f"🤖 Generating presentation: {topic}")
            
            # Step 1: Get RAG context if enabled
            rag_context = []
            if use_rag:
                print("🔍 Searching knowledge base...")
                rag_context = await self.ai_client.search_knowledge_base(topic)
                print(f"📚 Found {len(rag_context)} relevant documents")
            
            # Step 2: Generate outline
            print("📋 Creating presentation outline...")
            context = "\n".join([doc.get("content", "") for doc in rag_context])
            outline = await self.generate_presentation_outline(
                topic, audience, style, slide_count, context
            )
            
            # Step 3: Generate detailed slides
            print("🎨 Generating slide content...")
            slides = []
            
            for slide_info in outline.get("slides", []):
                slide_info.update({
                    "main_topic": topic,
                    "audience": audience,
                    "style": style,
                    "total_slides": slide_count
                })
                
                slide_content = await self.generate_slide_content(
                    slide_info, context, rag_context
                )
                slides.append(slide_content)
                print(f"✅ Generated slide {slide_info.get('slide_number', len(slides))}")
            
            # Step 4: Build final presentation JSON
            presentation = {
                "presentation": {
                    "title": outline.get("presentation_title", topic),
                    "author": "GenClip AI",
                    "description": f"AI-generated presentation about {topic}",
                    "config": {
                        "slide_size": "standard_4_3",
                        "default_transition": "fade",
                        "default_font": "Calibri"
                    }
                },
                "slides": slides
            }
            
            print(f"🎉 Generated {len(slides)} slides successfully!")
            return presentation
            
        except Exception as e:
            logger.error(f"Full presentation generation failed: {e}")
            raise AIServiceError(f"Failed to generate presentation: {e}")
    
    def _extract_json_from_response(self, response: str) -> Dict[str, Any]:
        """Extract JSON from AI response that might have extra text"""
        try:
            # Find JSON block in response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback: create basic slide structure
                return {
                    "type": "content",
                    "title": {
                        "text": "Generated Content",
                        "formatting": {"font_size": 28, "bold": True}
                    },
                    "elements": [
                        {
                            "type": "textbox",
                            "text": response[:500] + "..." if len(response) > 500 else response,
                            "position": {"x": 1, "y": 2},
                            "size": {"width": 8, "height": 4}
                        }
                    ]
                }
        except Exception as e:
            logger.error(f"JSON extraction failed: {e}")
            raise PromptError(f"Could not extract valid JSON: {e}")

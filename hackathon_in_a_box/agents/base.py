"""
Base agent class and common utilities for hackathon agents.
"""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from datetime import datetime

from langchain_openai import ChatOpenAI
from ..models.state import HackathonState, AgentResult, AgentStatus
from ..config import Config

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Base class for all hackathon agents.
    
    Provides common functionality for LLM interaction, error handling,
    and result management.
    """
    
    def __init__(self, config: Config, agent_name: str):
        """
        Initialize base agent.
        
        Args:
            config: Configuration object
            agent_name: Name of the agent
        """
        self.config = config
        self.agent_name = agent_name
        self.llm = ChatOpenAI(
            api_key=config.openai.api_key,
            model=config.openai.model,
            temperature=config.openai.temperature,
            max_tokens=config.openai.max_tokens
        )
        logger.info(f"Initialized {agent_name} agent with model {config.openai.model}")
    
    @abstractmethod
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute the agent's main functionality.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with execution results
        """
        pass
    
    def create_result(
        self,
        status: AgentStatus,
        output: Optional[Dict[str, Any]] = None,
        artifacts: Optional[list] = None,
        errors: Optional[list] = None,
        execution_time: Optional[float] = None
    ) -> AgentResult:
        """
        Create a standardized agent result.
        
        Args:
            status: Agent execution status
            output: Agent output data
            artifacts: List of created artifacts
            errors: List of errors encountered
            execution_time: Execution time in seconds
            
        Returns:
            AgentResult object
        """
        return AgentResult(
            agent_name=self.agent_name,
            status=status,
            output=output or {},
            artifacts=artifacts or [],
            errors=errors or [],
            execution_time=execution_time,
            timestamp=datetime.now()
        )
    
    async def safe_execute(self, state: HackathonState) -> AgentResult:
        """
        Safely execute the agent with error handling.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with execution results
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting execution of {self.agent_name} agent")
            result = await self.execute(state)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            result.execution_time = execution_time
            
            logger.info(f"Completed {self.agent_name} agent execution in {execution_time:.2f}s")
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Agent {self.agent_name} failed: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[error_msg],
                execution_time=execution_time
            )
    
    def _create_system_prompt(self, role_description: str, context: str = "") -> str:
        """
        Create a system prompt for the agent.
        
        Args:
            role_description: Description of the agent's role
            context: Additional context for the prompt
            
        Returns:
            System prompt string
        """
        base_prompt = f"""You are a {self.agent_name} agent in a hackathon team. 

Role: {role_description}

Guidelines:
- Be creative and innovative in your approach
- Focus on practical, implementable solutions
- Consider time constraints typical of hackathons
- Provide specific, actionable recommendations
- Format your responses in clear, structured manner
- Include both high-level strategy and specific details

{context}

Always respond with valid JSON when requested, and provide clear reasoning for your recommendations."""
        
        return base_prompt
    
    def _extract_json_from_response(self, response: str) -> Dict[str, Any]:
        """
        Extract JSON from LLM response, handling various formats.
        
        Args:
            response: Raw LLM response
            
        Returns:
            Extracted JSON data
        """
        import json
        import re
        
        # Try to find JSON blocks in the response
        json_pattern = r'```json\s*(.*?)\s*```'
        json_match = re.search(json_pattern, response, re.DOTALL)
        
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find JSON without code blocks
            json_pattern = r'\{.*\}'
            json_match = re.search(json_pattern, response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
            else:
                # Fallback: treat entire response as potential JSON
                json_str = response.strip()
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON from response: {e}")
            # Return a structured fallback
            return {
                "raw_response": response,
                "parsing_error": str(e),
                "agent": self.agent_name
            }
    
    def _save_artifact(self, content: str, filename: str, state: HackathonState) -> str:
        """
        Save an artifact to the project output directory.
        
        Args:
            content: File content
            filename: Filename
            state: Current hackathon state
            
        Returns:
            Path to saved file
        """
        import os
        
        # Create agent-specific directory
        agent_dir = os.path.join(state.output_directory, self.agent_name.lower())
        os.makedirs(agent_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(agent_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Saved artifact: {file_path}")
        return file_path

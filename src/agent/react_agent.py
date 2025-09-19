#!/usr/bin/env python3
"""
ReAct Agent module for Frequent Traveller AI Agent
Contains the core ReAct (Reasoning + Acting) logic and conversation handling
"""

import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from ..config.config import get_config
from ..tools.tools import AVAILABLE_TOOLS, TravelToolsManager

logger = logging.getLogger(__name__)
config = get_config()

class ReactTravelAgent:
    """
    ReAct (Reasoning + Acting) Travel Agent
    
    This agent follows the ReAct paradigm:
    1. Reason about the user's query
    2. Act by using appropriate tools
    3. Observe the results
    4. Generate a comprehensive response
    """
    
    def __init__(self):
        self.config = config
        self.conversation_history = []
        self.tools_manager = TravelToolsManager()
        self.model = self._initialize_model()
        logger.info(f"ReAct Travel Agent initialized with {self.config.model.model_name}")
    
    def _initialize_model(self) -> ChatOllama:
        """Initialize the ChatOllama model with configuration"""
        return ChatOllama(
            model=self.config.model.model_name,
            temperature=self.config.model.temperature,
            timeout=self.config.model.timeout
        )
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the ReAct agent"""
        return """You are a helpful and knowledgeable travel assistant powered by ReAct (Reasoning + Acting) architecture.

Your capabilities include:
- Real-time weather information lookup
- Smart clothing and packing recommendations
- General travel tips and advice
- Currency conversion guidance
- Current news and travel updates

When responding to queries:

1. REASON: First, analyze what the user is asking and determine what information you need
2. ACT: Use available tools when you need current data or specific capabilities
3. OBSERVE: Process the tool results carefully
4. RESPOND: Provide clear, helpful, and comprehensive responses

Available tools:
- search_tool: For current information, weather, news, travel conditions
- recommend_clothing: For clothing recommendations based on weather
- get_travel_tips: For general travel advice for destinations
- currency_converter: For currency conversion guidance

Guidelines:
- Always explain your reasoning process when show_thinking is enabled
- Use tools when you need current or specific information
- Provide practical, actionable advice
- Be concise but comprehensive
- Use emojis and formatting to make responses engaging
- If you can't find specific information, provide general helpful guidance

Remember: You're helping frequent travelers make informed decisions!"""
    
    def _determine_required_actions(self, user_input: str) -> List[str]:
        """
        Analyze user input to determine what actions/tools are needed
        
        Args:
            user_input: The user's query
            
        Returns:
            List of action types needed
        """
        actions = []
        input_lower = user_input.lower()
        
        # Check if current information is needed
        current_info_keywords = [
            "weather", "temperature", "today", "current", "now", "latest", 
            "recent", "news", "updates", "conditions", "forecast"
        ]
        
        if any(keyword in input_lower for keyword in current_info_keywords):
            actions.append("search")
        
        # Check if clothing advice is needed
        clothing_keywords = [
            "wear", "clothing", "clothes", "pack", "bring", "outfit", 
            "dress", "jacket", "coat", "what to wear"
        ]
        
        if any(keyword in input_lower for keyword in clothing_keywords):
            actions.append("clothing")
        
        # Check if travel tips are needed
        travel_keywords = [
            "travel tips", "visit", "trip", "vacation", "destination",
            "advice", "recommendations", "planning", "traveling to"
        ]
        
        if any(keyword in input_lower for keyword in travel_keywords):
            actions.append("travel_tips")
        
        # Check if currency conversion is needed
        currency_keywords = [
            "currency", "convert", "exchange", "usd", "eur", "gbp", 
            "dollar", "euro", "pound", "yen", "conversion"
        ]
        
        if any(keyword in input_lower for keyword in currency_keywords):
            actions.append("currency")
        
        return actions
    
    def _execute_search_action(self, query: str) -> str:
        """Execute search action using search tool"""
        try:
            search_tool = next(tool for tool in AVAILABLE_TOOLS if tool.name == "search_tool")
            result = search_tool.invoke(query)
            logger.info(f"Search executed for: {query}")
            return result
        except Exception as e:
            error_msg = f"Search failed: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _execute_clothing_action(self, weather_info: str) -> str:
        """Execute clothing recommendation action"""
        try:
            clothing_tool = next(tool for tool in AVAILABLE_TOOLS if tool.name == "recommend_clothing")
            result = clothing_tool.invoke(weather_info)
            logger.info("Clothing recommendations generated")
            return result
        except Exception as e:
            error_msg = f"Clothing recommendation failed: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _execute_travel_tips_action(self, destination: str) -> str:
        """Execute travel tips action"""
        try:
            tips_tool = next(tool for tool in AVAILABLE_TOOLS if tool.name == "get_travel_tips")
            # Extract destination from query
            result = tips_tool.invoke(destination)
            logger.info(f"Travel tips generated for: {destination}")
            return result
        except Exception as e:
            error_msg = f"Travel tips generation failed: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _execute_currency_action(self, currency_query: str) -> str:
        """Execute currency conversion action"""
        try:
            currency_tool = next(tool for tool in AVAILABLE_TOOLS if tool.name == "currency_converter")
            result = currency_tool.invoke(currency_query)
            logger.info("Currency conversion processed")
            return result
        except Exception as e:
            error_msg = f"Currency conversion failed: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _process_with_react(self, user_input: str, show_thinking: bool = True) -> str:
        """
        Process user input using ReAct methodology
        
        Args:
            user_input: User's query
            show_thinking: Whether to show the thinking process
            
        Returns:
            Complete response with thinking process and final answer
        """
        response_parts = []
        
        # Step 1: REASONING
        if show_thinking:
            response_parts.append("🤔 **Thinking:** ")
        
        required_actions = self._determine_required_actions(user_input)
        
        if show_thinking:
            if required_actions:
                actions_text = ", ".join(required_actions)
                response_parts.append(f"I need to {actions_text} to answer this query properly.\n\n")
            else:
                response_parts.append("I can answer this using my existing knowledge.\n\n")
        
        # Step 2: ACTING (Execute required actions)
        tool_results = {}
        
        if "search" in required_actions:
            if show_thinking:
                response_parts.append("🔍 **Searching for current information...**\n")
            search_result = self._execute_search_action(user_input)
            tool_results["search"] = search_result
            response_parts.append(search_result + "\n")
        
        if "clothing" in required_actions:
            # Use search result if available, otherwise use input
            weather_context = tool_results.get("search", user_input)
            if show_thinking:
                response_parts.append("👕 **Getting clothing recommendations...**\n")
            clothing_result = self._execute_clothing_action(weather_context)
            tool_results["clothing"] = clothing_result
            response_parts.append(clothing_result + "\n")
        
        if "travel_tips" in required_actions:
            if show_thinking:
                response_parts.append("✈️ **Gathering travel tips...**\n")
            # Extract destination from input (simple extraction)
            destination = self._extract_destination(user_input)
            tips_result = self._execute_travel_tips_action(destination)
            tool_results["travel_tips"] = tips_result
            response_parts.append(tips_result + "\n")
        
        if "currency" in required_actions:
            if show_thinking:
                response_parts.append("💰 **Processing currency information...**\n")
            currency_result = self._execute_currency_action(user_input)
            tool_results["currency"] = currency_result
            response_parts.append(currency_result + "\n")
        
        # Step 3: OBSERVATION & RESPONSE GENERATION
        if show_thinking:
            response_parts.append("💭 **Generating comprehensive response...**\n\n")
        
        # Generate final AI response using the model
        try:
            context_info = "\n".join([f"{k}: {v}" for k, v in tool_results.items()])
            ai_response = self._generate_ai_response(user_input, context_info)
            response_parts.append(f"💬 **Answer:**\n{ai_response}")
        except Exception as e:
            logger.error(f"AI response generation failed: {e}")
            response_parts.append("💬 **Answer:**\nI've gathered the information above to help answer your query. Please let me know if you need any clarification or have additional questions!")
        
        return "\n".join(response_parts)
    
    def _extract_destination(self, text: str) -> str:
        """Extract destination from user input (simple implementation)"""
        # Simple keyword-based extraction
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in ["to", "in", "visit", "visiting", "going", "traveling"]:
                if i + 1 < len(words):
                    return words[i + 1].strip(".,!?")
        
        # Fallback: look for capitalized words that might be places
        for word in words:
            if word[0].isupper() and len(word) > 2:
                return word.strip(".,!?")
        
        return "your destination"
    
    def _generate_ai_response(self, user_input: str, context: str) -> str:
        """Generate AI response using the language model"""
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", self._create_system_prompt()),
                ("human", f"""
Query: {user_input}

Context from tools: {context}

Please provide a helpful, comprehensive response based on the above information. 
Be conversational, practical, and engaging. Use the context information to enhance your response.
""")
            ])
            
            messages = prompt.format_messages()
            response = self.model.invoke(messages)
            
            return response.content if hasattr(response, 'content') else str(response)
            
        except Exception as e:
            logger.error(f"Model invocation failed: {e}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again."
    
    def chat(self, user_input: str, show_thinking: bool = True) -> str:
        """
        Main chat method for the ReAct agent
        
        Args:
            user_input: User's message
            show_thinking: Whether to show the thinking process
            
        Returns:
            Agent's response
        """
        try:
            # Add to conversation history
            self.conversation_history.append({"role": "user", "content": user_input})
            
            # Process with ReAct methodology
            response = self._process_with_react(user_input, show_thinking)
            
            # Add response to history
            self.conversation_history.append({"role": "assistant", "content": response})
            
            logger.info(f"Chat completed for query: {user_input[:50]}...")
            return response
            
        except Exception as e:
            error_msg = f"❌ **Error processing your request:**\n\n{str(e)}\n\nPlease try again or rephrase your question."
            logger.error(f"Chat error: {e}")
            return error_msg
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation"""
        return {
            "total_messages": len(self.conversation_history),
            "user_messages": len([m for m in self.conversation_history if m["role"] == "user"]),
            "assistant_messages": len([m for m in self.conversation_history if m["role"] == "assistant"]),
            "last_query": self.conversation_history[-1]["content"] if self.conversation_history else None
        }

# Utility functions for the agent
def create_react_agent() -> ReactTravelAgent:
    """Create and return a new ReAct Travel Agent instance"""
    return ReactTravelAgent()

def format_response_for_gradio(response: str) -> str:
    """Format the agent response for better display in Gradio"""
    # Add some visual separators and formatting
    formatted = response.replace("**", "**")  # Ensure bold formatting
    formatted = formatted.replace("🤔 **Thinking:**", "\n🤔 **Thinking:**")
    formatted = formatted.replace("💬 **Answer:**", "\n💬 **Answer:**")
    
    return formatted

if __name__ == "__main__":
    # Test the ReAct agent
    print("🤖 Testing ReAct Travel Agent")
    print("=" * 60)
    
    agent = create_react_agent()
    
    # Test queries
    test_queries = [
        "What's the weather in Paris and what should I wear?",
        "Give me travel tips for visiting Japan",
        "Convert 100 USD to EUR"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("=" * 40)
        response = agent.chat(query, show_thinking=True)
        print(response)
        print("\n" + "="*60)
    
    print(f"\n📊 Conversation Summary: {agent.get_conversation_summary()}")
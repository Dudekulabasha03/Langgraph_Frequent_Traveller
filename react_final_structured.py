#!/usr/bin/env python3
"""
Frequent Traveller AI Agent - Enhanced Structured Version
Main application file that integrates all components

This is the production-ready version with:
- Modular architecture
- Configuration management
- Comprehensive logging
- Error handling
- Professional UI design
"""

import sys
import os
import logging
from pathlib import Path

# Add src directory to Python path for imports
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

try:
    # Import our modules
    from src.config.config import get_config, setup_logging
    from src.agent.react_agent import create_react_agent, format_response_for_gradio
    from src.ui.interface import TravelUI
    from src.tools.tools import get_tools_info
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all required dependencies are installed:")
    print("pip install langchain-community langchain-ollama gradio tavily-python")
    sys.exit(1)

class FrequentTravellerApp:
    """
    Main application class for the Frequent Traveller AI Agent
    
    This class coordinates all components:
    - Configuration management
    - Agent initialization
    - UI creation and management
    - Error handling and logging
    """
    
    def __init__(self):
        """Initialize the application"""
        # Setup configuration and logging
        self.config = get_config()
        setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.agent = None
        self.ui = None
        
        self.logger.info(f"Initializing {self.config.app_name} v{self.config.version}")
    
    def _initialize_agent(self):
        """Initialize the ReAct agent"""
        try:
            self.agent = create_react_agent()
            self.logger.info("ReAct agent initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize agent: {e}")
            raise
    
    def _chat_handler(self, message: str, history: list, show_thinking: bool) -> str:
        """
        Handle chat messages from the UI
        
        Args:
            message: User's message
            history: Chat history (not used in current implementation)
            show_thinking: Whether to show AI thinking process
            
        Returns:
            Agent's response
        """
        try:
            if not message.strip():
                return "Please enter a message!"
            
            # Process message through the agent
            response = self.agent.chat(message, show_thinking)
            
            # Format response for better display
            formatted_response = format_response_for_gradio(response)
            
            self.logger.info(f"Chat processed successfully for: {message[:30]}...")
            return formatted_response
            
        except Exception as e:
            error_msg = f"❌ **Error:** {str(e)}\n\n**Troubleshooting:**\n• Check internet connection\n• Ensure Ollama is running\n• Try rephrasing your question"
            self.logger.error(f"Chat handler error: {e}")
            return error_msg
    
    def _clear_handler(self):
        """Handle chat clearing"""
        try:
            if self.agent:
                self.agent.clear_history()
            self.logger.info("Chat history cleared")
        except Exception as e:
            self.logger.error(f"Clear handler error: {e}")
    
    def _initialize_ui(self):
        """Initialize the user interface"""
        try:
            self.ui = TravelUI(
                chat_function=self._chat_handler,
                clear_function=self._clear_handler
            )
            self.logger.info("UI initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize UI: {e}")
            raise
    
    def _check_prerequisites(self) -> bool:
        """
        Check if all prerequisites are met
        
        Returns:
            True if all prerequisites are met, False otherwise
        """
        issues = []
        
        # Check if Tavily API key is set
        if not self.config.api.tavily_api_key or self.config.api.tavily_api_key == "your_api_key_here":
            issues.append("❌ Tavily API key not configured")
        else:
            self.logger.info("✅ Tavily API key configured")
        
        # Check model configuration
        if not self.config.model.model_name:
            issues.append("❌ AI model not configured")
        else:
            self.logger.info(f"✅ AI model configured: {self.config.model.model_name}")
        
        # Check if there are any issues
        if issues:
            print("🚨 Prerequisites Check Failed:")
            for issue in issues:
                print(f"   {issue}")
            print("\n📋 Setup Instructions:")
            print("   1. Get Tavily API key from https://tavily.com")
            print("   2. Set environment variable: export TAVILY_API_KEY='your_key'")
            print("   3. Make sure Ollama is running: ollama serve")
            print("   4. Install required model: ollama pull gemma2:9b")
            return False
        
        self.logger.info("✅ All prerequisites met")
        return True
    
    def _print_startup_info(self):
        """Print startup information"""
        print("🤖 " + "="*60)
        print(f"   {self.config.ui.title}")
        print(f"   {self.config.ui.description}")
        print("🤖 " + "="*60)
        print(f"📊 App Info:")
        print(f"   • Version: {self.config.version}")
        print(f"   • Model: {self.config.model.model_name}")
        print(f"   • Debug: {self.config.debug}")
        print(f"   • Port: {self.config.ui.server_port}")
        print("🤖 " + "="*60)
        print("🛠️ Available Tools:")
        
        tools_info = get_tools_info()
        for tool in tools_info:
            print(f"   • {tool['name']}: {tool['description'][:50]}...")
        
        print("🤖 " + "="*60)
        print("🚀 Starting application...")
    
    def run(self):
        """
        Main method to run the application
        """
        try:
            # Print startup information
            self._print_startup_info()
            
            # Check prerequisites
            if not self._check_prerequisites():
                return False
            
            # Initialize components
            self._initialize_agent()
            self._initialize_ui()
            
            # Create and launch the interface
            interface = self.ui.create_interface()
            
            print("✅ Application started successfully!")
            print(f"🌐 Interface will be available at: http://{self.config.ui.server_name}:{self.config.ui.server_port}")
            print("🌍 Shareable link will be created if share=True")
            print("\n💡 Example queries to try:")
            print("   • 'What's the weather in Paris and what should I wear?'")
            print("   • 'Give me travel tips for visiting Japan'")
            print("   • 'Convert 100 USD to EUR'")
            print("\n🔄 Press Ctrl+C to stop the application")
            
            # Launch the interface
            interface.launch(
                server_name=self.config.ui.server_name,
                server_port=self.config.ui.server_port,
                share=self.config.ui.share,
                debug=self.config.debug,
                show_error=True
            )
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n🛑 Application stopped by user")
            return True
            
        except Exception as e:
            self.logger.error(f"Application error: {e}")
            print(f"\n❌ Application failed to start: {e}")
            print("\n🔧 Troubleshooting:")
            print("   • Check if Ollama is running: ollama list")
            print("   • Verify model is installed: ollama pull gemma2:9b")
            print("   • Check internet connection for Tavily API")
            print("   • Review logs in 'logs/app.log' for detailed error info")
            return False

def main():
    """Main entry point"""
    try:
        app = FrequentTravellerApp()
        success = app.run()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)

# For backwards compatibility - simple chat function
def chat_with_react_simple(message: str, show_thinking: bool = True) -> str:
    """
    Simple chat function for backwards compatibility
    
    Args:
        message: User's message
        show_thinking: Whether to show thinking process
        
    Returns:
        Agent's response
    """
    try:
        # Create a simple agent instance
        agent = create_react_agent()
        response = agent.chat(message, show_thinking)
        return response
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    main()
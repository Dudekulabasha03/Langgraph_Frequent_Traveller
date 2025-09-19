#!/usr/bin/env python3
"""
Configuration module for Frequent Traveller AI Agent
Contains all app settings, API keys, and model configurations
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any
import logging

@dataclass
class APIConfig:
    """API configuration settings"""
    tavily_api_key: str = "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"
    search_max_results: int = 3
    search_timeout: int = 10

@dataclass
class ModelConfig:
    """AI Model configuration"""
    model_name: str = "gemma2:9b"
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout: int = 30

@dataclass
class UIConfig:
    """UI configuration for Gradio interface"""
    title: str = "🤖 Frequent Traveller AI Agent"
    description: str = "Your intelligent travel companion powered by ReAct Architecture"
    theme: str = "soft"
    height: int = 450
    share: bool = True
    server_name: str = "127.0.0.1"
    server_port: int = 7860

@dataclass
class AppConfig:
    """Main application configuration"""
    app_name: str = "Frequent_Traveller"
    version: str = "2.0.0"
    debug: bool = False
    log_level: str = "INFO"
    data_dir: str = "data"
    logs_dir: str = "logs"
    
    # Component configs
    api: APIConfig = None
    model: ModelConfig = None
    ui: UIConfig = None
    
    def __post_init__(self):
        """Initialize sub-configurations"""
        if self.api is None:
            self.api = APIConfig()
        if self.model is None:
            self.model = ModelConfig()
        if self.ui is None:
            self.ui = UIConfig()

class ConfigManager:
    """Configuration manager for the application"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file
        self.config = AppConfig()
        self._load_environment_variables()
        
    def _load_environment_variables(self):
        """Load configuration from environment variables"""
        
        # API Configuration
        if os.getenv("TAVILY_API_KEY"):
            self.config.api.tavily_api_key = os.getenv("TAVILY_API_KEY")
            
        if os.getenv("SEARCH_MAX_RESULTS"):
            self.config.api.search_max_results = int(os.getenv("SEARCH_MAX_RESULTS"))
            
        # Model Configuration
        if os.getenv("MODEL_NAME"):
            self.config.model.model_name = os.getenv("MODEL_NAME")
            
        if os.getenv("MODEL_TEMPERATURE"):
            self.config.model.temperature = float(os.getenv("MODEL_TEMPERATURE"))
            
        # UI Configuration
        if os.getenv("UI_SHARE"):
            self.config.ui.share = os.getenv("UI_SHARE").lower() == "true"
            
        if os.getenv("UI_PORT"):
            self.config.ui.server_port = int(os.getenv("UI_PORT"))
            
        # App Configuration
        if os.getenv("DEBUG"):
            self.config.debug = os.getenv("DEBUG").lower() == "true"
            
        if os.getenv("LOG_LEVEL"):
            self.config.log_level = os.getenv("LOG_LEVEL")
    
    def get_config(self) -> AppConfig:
        """Get the current configuration"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]):
        """Update configuration with new values"""
        for key, value in updates.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_level = getattr(logging, self.config.log_level.upper())
        
        # Create logs directory if it doesn't exist
        os.makedirs(self.config.logs_dir, exist_ok=True)
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'{self.config.logs_dir}/app.log'),
                logging.StreamHandler()
            ]
        )
        
        # Set up specific loggers
        logging.getLogger("langchain").setLevel(logging.WARNING)
        logging.getLogger("gradio").setLevel(logging.WARNING)

# Global configuration instance
config_manager = ConfigManager()
config = config_manager.get_config()

# Setup environment variables for APIs
os.environ["TAVILY_API_KEY"] = config.api.tavily_api_key

def get_config() -> AppConfig:
    """Get the global configuration"""
    return config

def setup_logging():
    """Setup application logging"""
    config_manager.setup_logging()

# Example usage and validation
if __name__ == "__main__":
    print("🔧 Configuration Test")
    print("=" * 50)
    print(f"App: {config.app_name} v{config.version}")
    print(f"Model: {config.model.model_name}")
    print(f"API Key: {'✅ Set' if config.api.tavily_api_key else '❌ Missing'}")
    print(f"UI Port: {config.ui.server_port}")
    print(f"Debug Mode: {config.debug}")
    print("=" * 50)
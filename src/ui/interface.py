#!/usr/bin/env python3
"""
UI module for Frequent Traveller AI Agent
Contains Gradio interface components and styling
"""

import gradio as gr
import logging
from typing import List, Tuple, Optional
from ..config.config import get_config

logger = logging.getLogger(__name__)
config = get_config()

class TravelUI:
    """Main UI class for the travel agent interface"""
    
    def __init__(self, chat_function, clear_function):
        self.config = config
        self.chat_function = chat_function
        self.clear_function = clear_function
        logger.info("Travel UI initialized")
    
    def create_custom_css(self) -> str:
        """Create custom CSS styling for the interface"""
        return """
        .gradio-container {
            max-width: 1200px !important;
            margin: auto !important;
        }
        .chat-message {
            padding: 10px !important;
            margin: 5px 0 !important;
            border-radius: 10px !important;
        }
        .user-message {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
        }
        .bot-message {
            background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%) !important;
            color: white !important;
        }
        .header-container {
            text-align: center;
            padding: 20px;
            background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
            border-radius: 15px;
            margin-bottom: 20px;
            color: white;
        }
        .feature-box {
            background: linear-gradient(135deg, #4facfe 10%, #00f2fe 90%);
            color: white;
            padding: 15px;
            border-radius: 15px;
            margin: 10px 0;
            border: none;
            box-shadow: 0 4px 15px rgba(79, 172, 254, 0.3);
            transition: transform 0.3s ease;
        }
        .feature-box:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(79, 172, 254, 0.4);
        }
        .feature-box h4 {
            margin: 0 0 8px 0;
            font-size: 16px;
        }
        .feature-box p {
            margin: 0;
            opacity: 0.9;
            font-size: 14px;
        }
        .example-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px;
            border-radius: 8px;
            margin: 5px;
        }
        """
    
    def create_header(self) -> gr.HTML:
        """Create the main header section"""
        header_html = f"""
        <div class="header-container">
            <h1>🤖 {self.config.ui.title}</h1>
            <h3>✈️ {self.config.ui.description}</h3>
            <p style="margin: 10px 0; font-size: 16px;">
                🌍 Real-time Weather • 👕 Smart Clothing Advice • 🔍 Live Web Search • 🧠 ReAct AI
            </p>
            <p style="margin: 5px 0; font-size: 14px; opacity: 0.9;">
                Powered by {self.config.model.model_name} via Ollama & Tavily Search
            </p>
        </div>
        """
        return gr.HTML(header_html)
    def create_features_info(self) -> gr.HTML:
        """Create features information section with matching color theme"""
        features_html = """
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin: 20px 0;">
            <div class="feature-box">
                <h4>🌤️ Real-time Weather</h4>
                <p>Get current weather conditions for any city worldwide</p>
            </div>
            <div class="feature-box">
                <h4>👕 Smart Clothing Advice</h4>
                <p>AI-powered outfit recommendations based on weather</p>
            </div>
            <div class="feature-box">
                <h4>✈️ Travel Tips</h4>
                <p>Get personalized travel advice for your destination</p>
            </div>
            <div class="feature-box">
                <h4>💰 Currency Info</h4>
                <p>Currency conversion guidance and tips</p>
            </div>
        </div>
        """
        return gr.HTML(features_html)
    
    def create_chatbot(self) -> gr.Chatbot:
        """Create the main chatbot interface"""
        return gr.Chatbot(
            [],
            elem_id="chatbot",
            height=self.config.ui.height,
            show_label=False,
            container=True,
            show_copy_button=True,
            bubble_full_width=False,
            avatar_images=("👤", "🤖"),
            elem_classes=["chat-container"]
        )
    
    def create_input_section(self) -> Tuple[gr.Textbox, gr.Button]:
        """Create the input section with textbox and send button"""
        with gr.Row():
            textbox = gr.Textbox(
                placeholder="Ask me about weather, travel tips, or anything travel-related...",
                container=False,
                scale=7,
                elem_id="user-input",
                show_label=False
            )
            send_btn = gr.Button(
                "🚀 Send",
                variant="primary",
                scale=1,
                elem_id="send-button"
            )
        return textbox, send_btn
    
    def create_control_section(self) -> Tuple[gr.Checkbox, gr.Button, gr.Button]:
        """Create control buttons and options"""
        with gr.Row():
            show_thinking = gr.Checkbox(
                label="🤔 Show AI thinking process",
                value=True,
                scale=2
            )
            clear_btn = gr.Button(
                "🗑️ Clear Chat",
                variant="secondary",
                scale=1
            )
            reset_btn = gr.Button(
                "🔄 Reset All",
                variant="secondary",
                scale=1
            )
        return show_thinking, clear_btn, reset_btn
    
    def create_examples(self, textbox: gr.Textbox) -> gr.Examples:
        """Create example queries"""
        examples = [
            "What's the weather in Paris and what should I wear?",
            "Is it cold in Tokyo right now? What clothes should I pack?",
            "Give me travel tips for visiting Iceland",
            "Convert 100 USD to EUR",
            "What's the best time to visit Thailand?",
            "Latest travel news and updates",
            "Weather conditions in New York today",
            "Travel safety tips for Southeast Asia"
        ]
        
        return gr.Examples(
            examples=examples,
            inputs=textbox,
            elem_id="example-queries"
        )
    
    def create_footer(self) -> gr.HTML:
        """Create footer with additional information"""
        footer_html = f"""
        <div style="text-align: center; padding: 20px; margin-top: 30px; border-top: 2px solid #e9ecef;">
            <h4>💡 How to Use</h4>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin: 15px 0;">
                <div class="example-box">
                    <strong>Weather Queries</strong><br>
                    "Weather in London"<br>
                    "What to wear in Tokyo?"
                </div>
                <div class="example-box">
                    <strong>Travel Planning</strong><br>
                    "Travel tips for Japan"<br>
                    "Best time to visit Bali"
                </div>
                <div class="example-box">
                    <strong>Current Info</strong><br>
                    "Latest travel news"<br>
                    "Flight updates"
                </div>
            </div>
            <p style="margin-top: 20px; color: #6c757d;">
                <strong>Version:</strong> {self.config.version} | 
                <strong>Model:</strong> {self.config.model.model_name} | 
                <strong>Made with ❤️ for frequent travelers</strong>
            </p>
        </div>
        """
        return gr.HTML(footer_html)
    
    def create_interface(self) -> gr.Blocks:
        """Create the complete Gradio interface"""
        # Choose theme based on config
        theme_map = {
            "soft": gr.themes.Soft(),
            "monochrome": gr.themes.Monochrome(),
            "glass": gr.themes.Glass(),
            "default": gr.themes.Default()
        }
        selected_theme = theme_map.get(self.config.ui.theme, gr.themes.Soft())
        
        with gr.Blocks(
            title=self.config.ui.title,
            theme=selected_theme,
            css=self.create_custom_css(),
            elem_id="main-container"
        ) as interface:
            
            # Header
            self.create_header()
            
            # Features info
            self.create_features_info()
            
            # Main chat interface
            chatbot = self.create_chatbot()
            
            # Input section
            textbox, send_btn = self.create_input_section()
            
            # Control section
            show_thinking, clear_btn, reset_btn = self.create_control_section()
            
            # Examples
            self.create_examples(textbox)
            
            # Footer
            self.create_footer()
            
            # Event handlers
            def handle_submit(message, history, show_thinking):
                """Handle message submission"""
                if not message.strip():
                    return history, ""
                
                try:
                    response = self.chat_function(message, history, show_thinking)
                    history.append((message, response))
                    return history, ""
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    history.append((message, error_msg))
                    logger.error(f"Chat error: {e}")
                    return history, ""
            
            def handle_clear():
                """Handle clear chat"""
                self.clear_function()
                return []
            
            def handle_reset():
                """Handle complete reset"""
                self.clear_function()
                return [], "", True
            
            # Wire up events
            send_btn.click(
                handle_submit,
                inputs=[textbox, chatbot, show_thinking],
                outputs=[chatbot, textbox]
            )
            
            textbox.submit(
                handle_submit,
                inputs=[textbox, chatbot, show_thinking],
                outputs=[chatbot, textbox]
            )
            
            clear_btn.click(
                handle_clear,
                outputs=[chatbot]
            )
            
            reset_btn.click(
                handle_reset,
                outputs=[chatbot, textbox, show_thinking]
            )
        
        return interface

def create_simple_interface(chat_function, clear_function) -> gr.Interface:
    """Create a simple interface for basic use cases"""
    config = get_config()
    
    interface = gr.Interface(
        fn=chat_function,
        inputs=[
            gr.Textbox(
                placeholder="Ask me about travel, weather, or anything!",
                label="Your Question"
            ),
            gr.Checkbox(label="Show thinking process", value=True)
        ],
        outputs=gr.Textbox(label="AI Response"),
        title=config.ui.title,
        description=config.ui.description,
        examples=[
            ["What's the weather in Paris and what should I wear?", True],
            ["Give me travel tips for Japan", True],
            ["Convert 100 USD to EUR", False]
        ],
        theme=gr.themes.Soft(),
        allow_flagging="never"
    )
    
    return interface

# Utility functions for UI components
def format_thinking_display(thinking_text: str) -> str:
    """Format the thinking process for better display"""
    if not thinking_text:
        return ""
    
    formatted = "🤔 **AI Thinking Process:**\n\n"
    formatted += thinking_text
    formatted += "\n" + "="*50 + "\n"
    
    return formatted

def format_error_message(error: Exception) -> str:
    """Format error messages for user display"""
    return f"""
❌ **Oops! Something went wrong**

**Error:** {str(error)}

**What you can try:**
• Check your internet connection
• Try rephrasing your question
• Make sure Ollama is running locally
• Restart the application if the issue persists

Need help? The AI is still learning and improving! 🤖✨
"""

if __name__ == "__main__":
    # Test UI components
    print("🎨 Testing UI Components")
    print("=" * 50)
    
    def dummy_chat(message, history, show_thinking):
        return f"Echo: {message}"
    
    def dummy_clear():
        pass
    
    ui = TravelUI(dummy_chat, dummy_clear)
    interface = ui.create_interface()
    
    print("UI interface created successfully!")
    print("=" * 50)
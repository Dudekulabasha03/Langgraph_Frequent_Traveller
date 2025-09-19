#!/usr/bin/env python3
import os
import gradio as gr
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_ollama import ChatOllama

# Setup
os.environ["TAVILY_API_KEY"] = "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"
search = TavilySearchResults()
model = ChatOllama(model="gemma2:9b")

def search_web(query):
    try:
        results = search.invoke(query)[:3]
        if not results:
            return "No results found"
        
        output = "🔍 **Search Results:**\n\n"
        for i, result in enumerate(results, 1):
            title = result.get('title', 'Untitled')
            content = result.get('content', '')[:120]
            output += f"**{i}. {title}**\n{content}...\n\n"
        return output
    except Exception as e:
        return f"Search error: {str(e)}"

def get_clothing_advice(weather):
    weather = weather.lower()
    if any(word in weather for word in ["snow", "freezing", "cold"]):
        return "🧥 **Wear**: Heavy coat, gloves, warm boots"
    elif any(word in weather for word in ["rain", "wet", "storm"]):
        return "🌧️ **Wear**: Raincoat, waterproof shoes, umbrella"
    elif any(word in weather for word in ["hot", "sunny", "warm"]):
        return "☀️ **Wear**: Light clothes, sunscreen, hat"
    else:
        return "👕 **Wear**: Light jacket or sweater"

def react_agent(user_input, show_thinking=True):
    response = ""
    
    if show_thinking:
        response += "🤔 **Thinking**: "
    
    # Check if search needed
    need_search = any(word in user_input.lower() for word in 
                     ["weather", "news", "today", "current", "latest", "now"])
    
    if need_search:
        if show_thinking:
            response += "Need current info → Searching web...\n\n"
        
        search_results = search_web(user_input)
        response += search_results + "\n"
        
        # Add clothing advice for weather queries
        if "weather" in user_input.lower() and "wear" in user_input.lower():
            clothing = get_clothing_advice(search_results)
            response += clothing + "\n\n"
    else:
        if show_thinking:
            response += "Using existing knowledge...\n\n"
    
    # Get AI response
    context = response if need_search else "No additional context"
    prompt = f"Answer: {user_input}\nContext: {context}\nBe helpful and concise."
    
    ai_response = model.invoke(prompt)
    ai_text = ai_response.content if hasattr(ai_response, 'content') else str(ai_response)
    
    response += f"💬 **Answer:**\n{ai_text}"
    return response

def chat_function(message, history, show_thinking):
    try:
        response = react_agent(message, show_thinking)
        history.append((message, response))
        return history, ""
    except Exception as e:
        error_response = f"❌ Error: {str(e)}"
        history.append((message, error_response))
        return history, ""

# Simple, clean UI
with gr.Blocks(title="ReAct Agent", theme=gr.themes.Soft()) as demo:
    gr.HTML("""
    <div style="text-align: center; padding: 20px;">
        <h1>🤖 ReAct AI Agent</h1>
        <h3>Gemma2:9b + Tavily Search</h3>
        <p>Ask about weather, news, or  any topic!</p>
    </div>
    """)
    
    chatbot = gr.Chatbot(
        height=450,
        show_label=False,
        container=True,
        show_copy_button=True
    )
    
    with gr.Row():
        msg = gr.Textbox(
            placeholder="Type your question here...",
            container=False,
            scale=7
        )
        send = gr.Button("Send", variant="primary", scale=1)
    
    show_thinking = gr.Checkbox(label="Show thinking process", value=True)
    clear = gr.Button("Clear Chat")
    
    # Examples
    gr.Examples([
        "What's the weather in Paris and what should I wear?",
        "Latest news about wheather in Delhi"
    ], inputs=msg)
    
    # Event handlers
    send.click(chat_function, [msg, chatbot, show_thinking], [chatbot, msg])
    msg.submit(chat_function, [msg, chatbot, show_thinking], [chatbot, msg])
    clear.click(lambda: [], outputs=chatbot)

if __name__ == "__main__":
    print("🚀 Starting ReAct Agent with Gemma2:9b...")
    demo.launch(share=True)

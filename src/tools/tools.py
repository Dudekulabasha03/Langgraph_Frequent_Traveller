#!/usr/bin/env python3
"""
Tools module for Frequent Traveller AI Agent
Contains all the tools used by the ReAct agent
"""

import json
import logging
from typing import List, Dict, Any, Optional
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain.tools import tool
from ..config.config import get_config

logger = logging.getLogger(__name__)
config = get_config()

class TravelToolsManager:
    """Manager for all travel-related tools"""
    
    def __init__(self):
        self.config = config
        self.search_engine = TavilySearchResults(
            max_results=self.config.api.search_max_results
        )
        logger.info("Travel tools manager initialized")
    
    def get_all_tools(self):
        """Get all available tools"""
        return [search_tool, recommend_clothing, get_travel_tips, currency_converter]

@tool
def search_tool(query: str) -> str:
    """
    Search the web for current information using Tavily API.
    
    Args:
        query: The search query string
        
    Returns:
        Formatted search results as a string
    """
    try:
        search = TavilySearchResults(max_results=config.api.search_max_results)
        results = search.invoke(query)
        
        if not results:
            return "No search results found for your query."
        
        formatted_results = "🔍 **Search Results:**\n\n"
        for i, result in enumerate(results[:3], 1):
            title = result.get('title', 'Untitled')
            content = result.get('content', '')[:150]
            url = result.get('url', '')
            
            formatted_results += f"**{i}. {title}**\n"
            formatted_results += f"{content}...\n"
            if url:
                formatted_results += f"Source: {url}\n\n"
        
        logger.info(f"Search completed for query: {query}")
        return formatted_results
        
    except Exception as e:
        error_msg = f"Search error: {str(e)}"
        logger.error(error_msg)
        return error_msg

@tool
def recommend_clothing(weather_description: str) -> str:
    """
    Recommend clothing based on weather conditions.
    
    Args:
        weather_description: Description of weather conditions
        
    Returns:
        Clothing recommendations as a formatted string
    """
    try:
        weather = weather_description.lower()
        recommendations = []
        
        # Temperature-based recommendations
        if any(word in weather for word in ["snow", "freezing", "blizzard", "ice"]):
            recommendations = [
                "🧥 Heavy winter coat or parka",
                "🧤 Warm gloves or mittens",
                "🥾 Waterproof winter boots",
                "🧣 Scarf and warm hat",
                "👖 Thermal underwear and warm pants"
            ]
            activity_note = "Perfect weather for winter sports or cozy indoor activities!"
            
        elif any(word in weather for word in ["cold", "chilly", "cool"]) or "°c" in weather:
            # Extract temperature if mentioned
            temp_match = None
            for word in weather.split():
                if "°" in word:
                    try:
                        temp_match = float(word.replace("°c", "").replace("°f", ""))
                        break
                    except:
                        pass
            
            if temp_match and temp_match < 10:  # Very cold
                recommendations = [
                    "🧥 Warm jacket or coat",
                    "👖 Long pants",
                    "🧤 Light gloves",
                    "🥾 Closed shoes or boots"
                ]
            else:  # Mildly cold
                recommendations = [
                    "🧥 Light jacket or sweater",
                    "👕 Long-sleeved shirt",
                    "👖 Jeans or long pants",
                    "👟 Comfortable shoes"
                ]
            activity_note = "Great weather for walking or outdoor sightseeing!"
            
        elif any(word in weather for word in ["rain", "shower", "storm", "wet", "drizzle"]):
            recommendations = [
                "🌧️ Waterproof raincoat or umbrella",
                "🥾 Waterproof shoes or rain boots",
                "🎒 Waterproof bag cover",
                "👖 Quick-dry pants",
                "👕 Moisture-wicking clothing"
            ]
            activity_note = "Good time for indoor attractions or covered markets!"
            
        elif any(word in weather for word in ["hot", "sunny", "warm", "heat"]):
            recommendations = [
                "👕 Light, breathable t-shirt",
                "🩳 Shorts or light pants",
                "👒 Sun hat or cap",
                "🕶️ Sunglasses",
                "🧴 Sunscreen (SPF 30+)",
                "👡 Comfortable sandals or breathable shoes"
            ]
            activity_note = "Perfect beach weather or for outdoor activities!"
            
        else:  # Mild/pleasant weather
            recommendations = [
                "👕 Comfortable t-shirt or light top",
                "👖 Jeans or casual pants",
                "🧥 Light jacket (for temperature changes)",
                "👟 Comfortable walking shoes"
            ]
            activity_note = "Great all-around weather for most activities!"
        
        # Format the response
        response = "👕 **Clothing Recommendations:**\n\n"
        for item in recommendations:
            response += f"• {item}\n"
        
        response += f"\n💡 **Activity Note:** {activity_note}"
        
        logger.info(f"Clothing recommendation generated for: {weather_description}")
        return response
        
    except Exception as e:
        error_msg = f"Error generating clothing recommendations: {str(e)}"
        logger.error(error_msg)
        return error_msg

@tool
def get_travel_tips(destination: str) -> str:
    """
    Provide general travel tips for a destination.
    
    Args:
        destination: The destination city or country
        
    Returns:
        Travel tips as a formatted string
    """
    try:
        # General travel tips that apply to most destinations
        tips = {
            "preparation": [
                "Check visa requirements and passport validity",
                "Research local customs and etiquette",
                "Download offline maps and translation apps",
                "Notify banks of travel plans",
                "Get travel insurance"
            ],
            "packing": [
                "Pack light and bring versatile clothing",
                "Keep important documents in multiple places",
                "Bring portable chargers and adapters",
                "Pack a basic first-aid kit",
                "Leave room for souvenirs"
            ],
            "safety": [
                "Research common scams in the area",
                "Keep emergency contacts handy",
                "Stay aware of your surroundings",
                "Use reputable transportation",
                "Keep valuables secure"
            ]
        }
        
        response = f"✈️ **Travel Tips for {destination.title()}:**\n\n"
        
        for category, tip_list in tips.items():
            response += f"**{category.title()}:**\n"
            for tip in tip_list:
                response += f"• {tip}\n"
            response += "\n"
        
        response += "💡 **Pro Tip:** Always research current local conditions and travel advisories before departure!"
        
        logger.info(f"Travel tips generated for: {destination}")
        return response
        
    except Exception as e:
        error_msg = f"Error generating travel tips: {str(e)}"
        logger.error(error_msg)
        return error_msg

@tool
def currency_converter(amount_and_currencies: str) -> str:
    """
    Provide general currency conversion guidance (static rates for demo).
    
    Args:
        amount_and_currencies: String like "100 USD to EUR" or "convert 50 dollars to euros"
        
    Returns:
        Currency conversion information
    """
    try:
        # Demo exchange rates (in production, you'd use a real API)
        rates = {
            "USD": {"EUR": 0.85, "GBP": 0.73, "JPY": 110, "CAD": 1.25, "AUD": 1.35},
            "EUR": {"USD": 1.18, "GBP": 0.86, "JPY": 130, "CAD": 1.47, "AUD": 1.59},
            "GBP": {"USD": 1.37, "EUR": 1.16, "JPY": 151, "CAD": 1.71, "AUD": 1.85}
        }
        
        text = amount_and_currencies.upper().replace("DOLLARS", "USD").replace("EUROS", "EUR")
        
        # Simple parsing (in production, use more robust parsing)
        if "TO" in text:
            parts = text.split("TO")
            from_part = parts[0].strip()
            to_currency = parts[1].strip()
            
            # Extract amount and from currency
            from_words = from_part.split()
            amount = None
            from_currency = None
            
            for word in from_words:
                try:
                    amount = float(word)
                except:
                    if word in rates:
                        from_currency = word
            
            if amount and from_currency and to_currency in rates.get(from_currency, {}):
                rate = rates[from_currency][to_currency]
                converted = amount * rate
                
                response = f"💰 **Currency Conversion:**\n\n"
                response += f"{amount} {from_currency} = {converted:.2f} {to_currency}\n"
                response += f"Exchange rate: 1 {from_currency} = {rate} {to_currency}\n\n"
                response += "⚠️ **Note:** These are demo rates. Check current rates before traveling!"
                
                return response
        
        # Fallback response
        response = "💰 **Currency Information:**\n\n"
        response += "For accurate currency conversion, I recommend:\n"
        response += "• Checking current rates on XE.com or similar services\n"
        response += "• Using currency converter apps like XE Currency\n"
        response += "• Checking with your bank for current exchange rates\n"
        response += "• Using ATMs abroad for better rates than currency exchange booths"
        
        return response
        
    except Exception as e:
        error_msg = f"Error with currency conversion: {str(e)}"
        logger.error(error_msg)
        return error_msg

# Tool registry for easy access
AVAILABLE_TOOLS = [search_tool, recommend_clothing, get_travel_tips, currency_converter]

def get_tools_info():
    """Get information about all available tools"""
    tools_info = []
    for tool in AVAILABLE_TOOLS:
        tools_info.append({
            "name": tool.name,
            "description": tool.description,
            "args": tool.args if hasattr(tool, 'args') else {}
        })
    return tools_info

if __name__ == "__main__":
    # Test the tools
    print("🛠️ Testing Travel Tools")
    print("=" * 50)
    
    # Test search tool
    print("Testing search tool...")
    result = search_tool.invoke("weather in Paris")
    print(f"Search result: {result[:100]}...")
    
    # Test clothing recommendations
    print("\nTesting clothing tool...")
    result = recommend_clothing.invoke("sunny and warm, 25°C")
    print(f"Clothing result: {result}")
    
    print("=" * 50)
"""
TravelBuddy AI - Multi-Agent System
Core agent implementations using Google Gemini and ADK patterns
"""

import google.generativeai as genai
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from config.settings import settings
from agents.prompts import *
from agents.schemas import *
from tools.search_tools import FlightSearchTool, HotelSearchTool, ActivitySearchTool
from tools.database import TripDatabase


console = Console()


class BaseAgent:
    """Base agent class with Gemini integration"""
    
    def __init__(self, name: str, system_prompt: str, temperature: float = 0.7):
        self.name = name
        self.system_prompt = system_prompt
        self.temperature = temperature
        
        # Configure Gemini
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(
            'gemini-2.0-flash-exp',  # Latest available model
            system_instruction=system_prompt
        )
        
        # Start chat session
        self.chat = self.model.start_chat(history=[])
    
    def send_message(self, message: str) -> str:
        """Send message to agent and get response"""
        try:
            response = self.chat.send_message(message)
            return response.text
        except Exception as e:
            console.print(f"[red]Error in {self.name}: {str(e)}[/red]")
            return f"Error: {str(e)}"
    
    def send_message_with_context(self, message: str, context: Dict[str, Any]) -> str:
        """Send message with additional context"""
        full_message = f"{message}\n\nContext: {json.dumps(context, indent=2)}"
        return self.send_message(full_message)


class InputUnderstandingAgent(BaseAgent):
    """Agent that extracts structured trip intent from natural language"""
    
    def __init__(self):
        super().__init__(
            name="Input Understanding Agent",
            system_prompt=EXTRACTION_PROMPT,
            temperature=0.3  # Lower temperature for structured extraction
        )
    
    def extract_trip_request(self, user_input: str) -> TripRequest:
        """Extract structured trip request from natural language"""
        
        extraction_query = f"""
        Extract the following information from this trip request:
        "{user_input}"
        
        Provide the information in this exact JSON format:
        {{
            "destination": "city, country",
            "duration_days": number,
            "budget": number or null,
            "departure_date": "YYYY-MM-DD" or null,
            "trip_type": "leisure/business/adventure/romantic/family",
            "num_travelers": number,
            "preferences": "any special preferences mentioned"
        }}
        
        Only return the JSON, no other text.
        """
        
        response = self.send_message(extraction_query)
        
        try:
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            return TripRequest(**data)
        except Exception as e:
            console.print(f"[yellow]Warning: Could not parse extraction: {e}[/yellow]")
            # Return default request
            return TripRequest(
                destination=user_input,
                duration_days=4,
                num_travelers=1
            )


class FlightSearchAgent(BaseAgent):
    """Agent that searches and recommends flights"""
    
    def __init__(self):
        super().__init__(
            name="Flight Search Agent",
            system_prompt=FLIGHT_SEARCH_PROMPT
        )
        self.search_tool = FlightSearchTool()
    
    def search_flights(self, trip_request: TripRequest, origin: str = "Your City") -> List[FlightOption]:
        """Search for flight options"""
        
        # Determine departure date
        if trip_request.departure_date:
            departure_date = trip_request.departure_date.strftime("%Y-%m-%d")
        else:
            # Default to 2 weeks from now
            departure_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
        
        # Search for flights
        flight_results = self.search_tool.search_flights(
            origin=origin,
            destination=trip_request.destination,
            departure_date=departure_date,
            num_travelers=trip_request.num_travelers,
            max_budget=trip_request.budget * 0.3 if trip_request.budget else None  # 30% of budget for flights
        )
        
        # Convert to FlightOption objects
        flights = []
        for f in flight_results:
            flights.append(FlightOption(
                airline=f["airline"],
                departure_time=f["departure_time"],
                arrival_time=f["arrival_time"],
                duration=f["duration"],
                price=f["price_per_person"],
                stops=f["stops"],
                booking_url=f.get("booking_url")
            ))
        
        return flights
    
    def recommend_best_flight(self, flights: List[FlightOption]) -> str:
        """Get AI recommendation for best flight"""
        
        flights_data = [f.model_dump() for f in flights]
        
        recommendation_query = f"""
        Based on these flight options:
        {json.dumps(flights_data, indent=2)}
        
        Recommend the best option considering:
        - Price
        - Flight duration
        - Number of stops
        - Departure/arrival times
        
        Provide a brief recommendation (2-3 sentences).
        """
        
        return self.send_message(recommendation_query)


class HotelSearchAgent(BaseAgent):
    """Agent that searches and recommends hotels"""
    
    def __init__(self):
        super().__init__(
            name="Hotel Search Agent",
            system_prompt=HOTEL_SEARCH_PROMPT
        )
        self.search_tool = HotelSearchTool()
    
    def search_hotels(self, trip_request: TripRequest) -> List[HotelOption]:
        """Search for hotel options"""
        
        # Determine dates
        if trip_request.departure_date:
            check_in = trip_request.departure_date.strftime("%Y-%m-%d")
            check_out = (trip_request.departure_date + timedelta(days=trip_request.duration_days)).strftime("%Y-%m-%d")
        else:
            check_in = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
            check_out = (datetime.now() + timedelta(days=14 + trip_request.duration_days)).strftime("%Y-%m-%d")
        
        # Calculate max price per night (40% of budget divided by nights)
        max_price = None
        if trip_request.budget:
            max_price = (trip_request.budget * 0.4) / trip_request.duration_days
        
        # Search for hotels
        hotel_results = self.search_tool.search_hotels(
            destination=trip_request.destination,
            check_in=check_in,
            check_out=check_out,
            num_travelers=trip_request.num_travelers,
            max_price_per_night=max_price
        )
        
        # Convert to HotelOption objects
        hotels = []
        for h in hotel_results:
            hotels.append(HotelOption(
                name=h["name"],
                rating=h["rating"],
                price_per_night=h["price_per_night"],
                location=h["location"],
                amenities=h["amenities"],
                distance_from_center=h.get("distance_from_center"),
                booking_url=h.get("booking_url")
            ))
        
        return hotels
    
    def recommend_best_hotel(self, hotels: List[HotelOption]) -> str:
        """Get AI recommendation for best hotel"""
        
        hotels_data = [h.model_dump() for h in hotels]
        
        recommendation_query = f"""
        Based on these hotel options:
        {json.dumps(hotels_data, indent=2)}
        
        Recommend the best option considering:
        - Value for money
        - Location
        - Ratings
        - Amenities
        
        Provide a brief recommendation (2-3 sentences).
        """
        
        return self.send_message(recommendation_query)


class ItineraryAgent(BaseAgent):
    """Agent that creates detailed day-by-day itineraries"""
    
    def __init__(self):
        super().__init__(
            name="Itinerary Planning Agent",
            system_prompt=ITINERARY_PROMPT
        )
        self.activity_tool = ActivitySearchTool()
    
    def create_itinerary(self, trip_request: TripRequest) -> List[DayItinerary]:
        """Create day-by-day itinerary"""
        
        # Get activities
        activities = self.activity_tool.search_activities(
            destination=trip_request.destination,
            trip_type=trip_request.trip_type.value if trip_request.trip_type else "leisure"
        )
        
        # Ask Gemini to create the itinerary
        itinerary_query = f"""
        Create a {trip_request.duration_days}-day itinerary for {trip_request.destination}.
        
        Trip details:
        - Type: {trip_request.trip_type}
        - Travelers: {trip_request.num_travelers}
        - Preferences: {trip_request.preferences or "None"}
        
        Available activities:
        {json.dumps(activities, indent=2)}
        
        For each day, provide:
        1. Morning activity
        2. Lunch suggestion
        3. Afternoon activity
        4. Dinner suggestion
        5. Evening activity (optional)
        
        Format as JSON array with this structure for each day:
        {{
            "day_number": 1,
            "activities": [
                {{"name": "...", "description": "...", "category": "...", "estimated_duration": "...", "estimated_cost": 0.0, "location": "..."}}
            ],
            "meals": ["Breakfast at...", "Lunch at...", "Dinner at..."],
            "estimated_cost": 0.0,
            "notes": "Travel tips for the day"
        }}
        
        Return only the JSON array, no other text.
        """
        
        response = self.send_message(itinerary_query)
        
        try:
            # Extract JSON
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            json_str = response[json_start:json_end]
            itinerary_data = json.loads(json_str)
            
            itineraries = []
            for day_data in itinerary_data:
                # Convert activities
                activities_list = []
                for act in day_data.get("activities", []):
                    activities_list.append(Activity(**act))
                
                itineraries.append(DayItinerary(
                    day_number=day_data["day_number"],
                    activities=activities_list,
                    meals=day_data.get("meals", []),
                    accommodation="Hotel (see accommodations section)",
                    estimated_cost=day_data.get("estimated_cost", 0),
                    notes=day_data.get("notes")
                ))
            
            return itineraries
        except Exception as e:
            console.print(f"[yellow]Warning: Could not parse itinerary: {e}[/yellow]")
            return []


class CoordinatorAgent(BaseAgent):
    """Main coordinator that orchestrates all sub-agents"""
    
    def __init__(self):
        super().__init__(
            name="Coordinator Agent",
            system_prompt=COORDINATOR_PROMPT
        )
        
        # Initialize sub-agents
        self.input_agent = InputUnderstandingAgent()
        self.flight_agent = FlightSearchAgent()
        self.hotel_agent = HotelSearchAgent()
        self.itinerary_agent = ItineraryAgent()
        
        # Initialize database
        self.database = TripDatabase()
        
        # Session management
        self.session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.conversation_history = []
    
    def process_request(self, user_input: str, origin: str = "Your City") -> Dict[str, Any]:
        """Process complete trip planning request"""
        
        console.print(Panel.fit("🤖 TravelBuddy AI Processing Your Request...", style="bold blue"))
        
        # Step 1: Extract trip request
        console.print("\n[cyan]📝 Understanding your request...[/cyan]")
        trip_request = self.input_agent.extract_trip_request(user_input)
        console.print(f"[green]✓ Destination: {trip_request.destination}[/green]")
        console.print(f"[green]✓ Duration: {trip_request.duration_days} days[/green]")
        console.print(f"[green]✓ Travelers: {trip_request.num_travelers}[/green]")
        if trip_request.budget:
            console.print(f"[green]✓ Budget: ${trip_request.budget:.2f}[/green]")
        
        # Step 2: Search flights
        console.print("\n[cyan]✈️  Searching for best flights...[/cyan]")
        flights = self.flight_agent.search_flights(trip_request, origin)
        console.print(f"[green]✓ Found {len(flights)} flight options[/green]")
        
        # Step 3: Search hotels
        console.print("\n[cyan]🏨 Finding accommodations...[/cyan]")
        hotels = self.hotel_agent.search_hotels(trip_request)
        console.print(f"[green]✓ Found {len(hotels)} hotel options[/green]")
        
        # Step 4: Create itinerary
        console.print("\n[cyan]📅 Creating your itinerary...[/cyan]")
        itinerary = self.itinerary_agent.create_itinerary(trip_request)
        console.print(f"[green]✓ Created {len(itinerary)}-day itinerary[/green]")
        
        # Step 5: Calculate total cost
        flight_cost = flights[0].price * trip_request.num_travelers if flights else 0
        hotel_cost = hotels[0].price_per_night * trip_request.duration_days if hotels else 0
        activities_cost = sum(day.estimated_cost for day in itinerary)
        total_cost = flight_cost + hotel_cost + activities_cost
        
        # Step 6: Create trip plan
        trip_plan = {
            "trip_id": f"trip_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "destination": trip_request.destination,
            "duration_days": trip_request.duration_days,
            "total_budget": trip_request.budget,
            "estimated_cost": total_cost,
            "num_travelers": trip_request.num_travelers,
            "flights": [f.model_dump() for f in flights],
            "hotels": [h.model_dump() for h in hotels],
            "itinerary": [day.model_dump() for day in itinerary],
            "created_at": datetime.now().isoformat()
        }
        
        # Save to database
        trip_id = self.database.save_trip(trip_plan)
        console.print(f"\n[green]✓ Trip saved with ID: {trip_id}[/green]")
        
        return trip_plan

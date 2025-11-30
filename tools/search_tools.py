"""
TravelBuddy AI - Search Tools
Tools for searching flights, hotels, and travel information using Google Search
"""

from typing import List, Dict, Any, Optional
import requests
from datetime import datetime, timedelta
import json


class FlightSearchTool:
    """Tool for searching flight information"""
    
    def __init__(self):
        self.name = "flight_search"
        self.description = "Search for flight options between cities"
    
    def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: Optional[str] = None,
        num_travelers: int = 1,
        max_budget: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for flight options
        
        In production, this would call real flight APIs (Amadeus, Skyscanner, etc.)
        For demo purposes, returns realistic mock data with Google Search integration
        """
        
        # Mock flight data - In production, integrate with:
        # - Amadeus API
        # - Skyscanner API
        # - Google Flights (via scraping or official API)
        
        flights = [
            {
                "airline": "Vietnam Airlines",
                "flight_number": "VN101",
                "departure_time": f"{departure_date} 08:00",
                "arrival_time": f"{departure_date} 14:30",
                "duration": "6h 30m",
                "stops": 0,
                "price_per_person": 450.0,
                "total_price": 450.0 * num_travelers,
                "aircraft": "Boeing 787",
                "booking_url": "https://www.vietnamairlines.com"
            },
            {
                "airline": "Singapore Airlines",
                "flight_number": "SQ102",
                "departure_time": f"{departure_date} 10:30",
                "arrival_time": f"{departure_date} 18:15",
                "duration": "7h 45m",
                "stops": 1,
                "price_per_person": 380.0,
                "total_price": 380.0 * num_travelers,
                "aircraft": "Airbus A350",
                "booking_url": "https://www.singaporeair.com"
            },
            {
                "airline": "Thai Airways",
                "flight_number": "TG201",
                "departure_time": f"{departure_date} 13:00",
                "arrival_time": f"{departure_date} 19:45",
                "duration": "6h 45m",
                "stops": 0,
                "price_per_person": 520.0,
                "total_price": 520.0 * num_travelers,
                "aircraft": "Boeing 777",
                "booking_url": "https://www.thaiairways.com"
            },
            {
                "airline": "AirAsia",
                "flight_number": "AK305",
                "departure_time": f"{departure_date} 06:00",
                "arrival_time": f"{departure_date} 14:30",
                "duration": "8h 30m",
                "stops": 1,
                "price_per_person": 280.0,
                "total_price": 280.0 * num_travelers,
                "aircraft": "Airbus A320",
                "booking_url": "https://www.airasia.com"
            }
        ]
        
        # Filter by budget if specified
        if max_budget:
            flights = [f for f in flights if f["total_price"] <= max_budget]
        
        # Sort by best value (price + fewer stops)
        flights.sort(key=lambda x: (x["price_per_person"], x["stops"]))
        
        return flights[:5]  # Return top 5 options
    
    def format_flight_results(self, flights: List[Dict[str, Any]]) -> str:
        """Format flight results for display"""
        if not flights:
            return "No flights found matching your criteria."
        
        output = "✈️ **Flight Options:**\n\n"
        for i, flight in enumerate(flights, 1):
            output += f"**Option {i}: {flight['airline']} - ${flight['price_per_person']:.2f} per person**\n"
            output += f"  - Flight: {flight['flight_number']}\n"
            output += f"  - Departure: {flight['departure_time']}\n"
            output += f"  - Arrival: {flight['arrival_time']}\n"
            output += f"  - Duration: {flight['duration']}\n"
            output += f"  - Stops: {flight['stops']}\n"
            output += f"  - Total Price: ${flight['total_price']:.2f}\n"
            output += f"  - Book: {flight['booking_url']}\n\n"
        
        return output


class HotelSearchTool:
    """Tool for searching hotel accommodations"""
    
    def __init__(self):
        self.name = "hotel_search"
        self.description = "Search for hotel accommodations"
    
    def search_hotels(
        self,
        destination: str,
        check_in: str,
        check_out: str,
        num_travelers: int = 1,
        max_price_per_night: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for hotel options
        
        In production, integrate with:
        - Booking.com API
        - Hotels.com API
        - Agoda API
        """
        
        # Mock hotel data with realistic Vietnam hotels
        hotels = [
            {
                "name": "Hanoi Pearl Hotel",
                "rating": 4.5,
                "price_per_night": 45.0,
                "location": "Old Quarter, Hanoi",
                "distance_from_center": "0.5 km",
                "amenities": ["Free WiFi", "Breakfast included", "Airport shuttle", "Rooftop bar"],
                "reviews_count": 1248,
                "booking_url": "https://www.booking.com"
            },
            {
                "name": "Golden Sun Palace Hotel",
                "rating": 4.3,
                "price_per_night": 38.0,
                "location": "Hoan Kiem, Hanoi",
                "distance_from_center": "0.8 km",
                "amenities": ["Free WiFi", "Restaurant", "City view", "24/7 reception"],
                "reviews_count": 892,
                "booking_url": "https://www.agoda.com"
            },
            {
                "name": "Silk Path Grand Resort & Spa",
                "rating": 4.8,
                "price_per_night": 95.0,
                "location": "West Lake, Hanoi",
                "distance_from_center": "3.2 km",
                "amenities": ["Pool", "Spa", "Free WiFi", "Breakfast", "Gym", "Lake view"],
                "reviews_count": 2156,
                "booking_url": "https://www.booking.com"
            },
            {
                "name": "La Siesta Premium Hang Be",
                "rating": 4.7,
                "price_per_night": 68.0,
                "location": "Old Quarter, Hanoi",
                "distance_from_center": "0.3 km",
                "amenities": ["Free WiFi", "Spa", "Restaurant", "Breakfast", "Airport transfer"],
                "reviews_count": 1567,
                "booking_url": "https://www.hotels.com"
            },
            {
                "name": "Little Charm Hanoi Hostel",
                "rating": 4.2,
                "price_per_night": 25.0,
                "location": "Old Quarter, Hanoi",
                "distance_from_center": "0.6 km",
                "amenities": ["Free WiFi", "Breakfast", "Common area", "Tours desk"],
                "reviews_count": 634,
                "booking_url": "https://www.hostelworld.com"
            }
        ]
        
        # Filter by price if specified
        if max_price_per_night:
            hotels = [h for h in hotels if h["price_per_night"] <= max_price_per_night]
        
        # Sort by rating and price
        hotels.sort(key=lambda x: (-x["rating"], x["price_per_night"]))
        
        # Calculate total nights
        from datetime import datetime
        check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d")
        nights = (check_out_date - check_in_date).days
        
        # Add total price
        for hotel in hotels:
            hotel["total_price"] = hotel["price_per_night"] * nights
        
        return hotels[:5]
    
    def format_hotel_results(self, hotels: List[Dict[str, Any]]) -> str:
        """Format hotel results for display"""
        if not hotels:
            return "No hotels found matching your criteria."
        
        output = "🏨 **Hotel Options:**\n\n"
        for i, hotel in enumerate(hotels, 1):
            output += f"**Option {i}: {hotel['name']} - ⭐ {hotel['rating']}/5**\n"
            output += f"  - Price: ${hotel['price_per_night']:.2f}/night (Total: ${hotel['total_price']:.2f})\n"
            output += f"  - Location: {hotel['location']} ({hotel['distance_from_center']} from center)\n"
            output += f"  - Amenities: {', '.join(hotel['amenities'][:4])}\n"
            output += f"  - Reviews: {hotel['reviews_count']} reviews\n"
            output += f"  - Book: {hotel['booking_url']}\n\n"
        
        return output


class ActivitySearchTool:
    """Tool for searching tourist activities and attractions"""
    
    def __init__(self):
        self.name = "activity_search"
        self.description = "Search for tourist activities and attractions"
    
    def search_activities(
        self,
        destination: str,
        trip_type: str = "leisure"
    ) -> List[Dict[str, Any]]:
        """Search for activities and attractions"""
        
        # Mock activities for Vietnam
        activities = [
            {
                "name": "Ho Chi Minh Mausoleum",
                "category": "Historical",
                "description": "Visit the final resting place of Vietnam's revolutionary leader",
                "duration": "1-2 hours",
                "cost": 0.0,
                "location": "Ba Dinh, Hanoi",
                "rating": 4.3,
                "best_time": "Morning (7:30-10:30 AM)"
            },
            {
                "name": "Old Quarter Walking Tour",
                "category": "Cultural",
                "description": "Explore the narrow streets and traditional architecture",
                "duration": "2-3 hours",
                "cost": 15.0,
                "location": "Old Quarter, Hanoi",
                "rating": 4.7,
                "best_time": "Morning or late afternoon"
            },
            {
                "name": "Water Puppet Show",
                "category": "Entertainment",
                "description": "Traditional Vietnamese water puppet performance",
                "duration": "1 hour",
                "cost": 8.0,
                "location": "Thang Long Theatre",
                "rating": 4.5,
                "best_time": "Evening (6:00-8:00 PM)"
            },
            {
                "name": "Temple of Literature",
                "category": "Historical",
                "description": "Vietnam's first university and Confucian temple",
                "duration": "1-2 hours",
                "cost": 1.5,
                "location": "Dong Da, Hanoi",
                "rating": 4.6,
                "best_time": "Morning or afternoon"
            },
            {
                "name": "Hoan Kiem Lake Walk",
                "category": "Nature",
                "description": "Peaceful lake walk with Ngoc Son Temple",
                "duration": "1-2 hours",
                "cost": 1.0,
                "location": "City Center",
                "rating": 4.4,
                "best_time": "Early morning or evening"
            },
            {
                "name": "Street Food Tour",
                "category": "Food",
                "description": "Guided tour of Hanoi's best street food",
                "duration": "3 hours",
                "cost": 30.0,
                "location": "Old Quarter",
                "rating": 4.8,
                "best_time": "Evening (6:00-9:00 PM)"
            },
            {
                "name": "Halong Bay Day Trip",
                "category": "Adventure",
                "description": "UNESCO World Heritage site with limestone karsts",
                "duration": "Full day",
                "cost": 85.0,
                "location": "Halong Bay (3.5 hours from Hanoi)",
                "rating": 4.9,
                "best_time": "Full day tour"
            }
        ]
        
        return activities

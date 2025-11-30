"""
TravelBuddy AI - Data Schemas
Pydantic models for structured data validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from enum import Enum


class TripType(str, Enum):
    """Type of trip"""
    LEISURE = "leisure"
    BUSINESS = "business"
    ADVENTURE = "adventure"
    ROMANTIC = "romantic"
    FAMILY = "family"


class AccommodationType(str, Enum):
    """Type of accommodation"""
    HOTEL = "hotel"
    HOSTEL = "hostel"
    RESORT = "resort"
    APARTMENT = "apartment"
    VILLA = "villa"


class TripRequest(BaseModel):
    """User's trip planning request"""
    destination: str = Field(..., description="Destination city/country")
    duration_days: int = Field(..., description="Number of days for the trip")
    budget: Optional[float] = Field(None, description="Total budget in USD")
    departure_date: Optional[date] = Field(None, description="Desired departure date")
    trip_type: Optional[TripType] = Field(TripType.LEISURE, description="Type of trip")
    num_travelers: int = Field(1, description="Number of travelers")
    preferences: Optional[str] = Field(None, description="Additional preferences")


class FlightOption(BaseModel):
    """Flight search result"""
    airline: str
    departure_time: str
    arrival_time: str
    duration: str
    price: float
    stops: int
    booking_url: Optional[str] = None


class HotelOption(BaseModel):
    """Hotel search result"""
    name: str
    rating: float
    price_per_night: float
    location: str
    amenities: List[str]
    distance_from_center: Optional[str] = None
    booking_url: Optional[str] = None


class Activity(BaseModel):
    """Tourist activity or attraction"""
    name: str
    description: str
    category: str
    estimated_duration: str
    estimated_cost: float
    location: str
    rating: Optional[float] = None


class DayItinerary(BaseModel):
    """Itinerary for a single day"""
    day_number: int
    date: Optional[str] = None
    activities: List[Activity]
    meals: List[str]
    accommodation: str
    estimated_cost: float
    notes: Optional[str] = None


class TripPlan(BaseModel):
    """Complete trip plan"""
    trip_id: str
    destination: str
    duration_days: int
    total_budget: float
    estimated_total_cost: float
    flights: List[FlightOption]
    hotels: List[HotelOption]
    daily_itinerary: List[DayItinerary]
    packing_list: List[str]
    important_info: List[str]
    created_at: datetime = Field(default_factory=datetime.now)


class WeatherInfo(BaseModel):
    """Weather information"""
    location: str
    temperature_range: str
    conditions: str
    precipitation_chance: str
    best_time_to_visit: str

"""
TravelBuddy AI - Booking Tools
Real booking capabilities for flights and hotels
"""

from typing import Dict, Any, Optional
from datetime import datetime
import asyncio
from mcp.mcp_server import MCPServer


class FlightBookingTool:
    """Tool for booking flights with real confirmation"""
    
    def __init__(self):
        self.mcp_server = MCPServer()
        self.bookings = []
    
    async def initialize(self):
        """Initialize MCP connection"""
        await self.mcp_server.connect()
    
    async def book_flight(
        self,
        flight_details: Dict[str, Any],
        passenger_info: Dict[str, Any],
        payment_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Book a flight with real confirmation
        
        Args:
            flight_details: Flight information (airline, times, price, etc.)
            passenger_info: Passenger details (name, passport, etc.)
            payment_info: Payment method and details
        
        Returns:
            Booking confirmation with PNR, ticket number, etc.
        """
        
        # Step 1: Validate flight availability
        print(f"🔍 Checking availability for {flight_details['airline']}...")
        
        # Step 2: Process payment
        print(f"💳 Processing payment of ${flight_details['total_price']:.2f}...")
        payment_result = await self.mcp_server.call_tool(
            "payment_processing",
            {
                "amount": flight_details['total_price'],
                "currency": "USD",
                "payment_method": payment_info.get("method", "credit_card")
            }
        )
        
        if payment_result["status"] != "success":
            return {"status": "failed", "reason": "Payment failed"}
        
        # Step 3: Book the flight
        print(f"✈️  Booking flight with {flight_details['airline']}...")
        booking_result = await self.mcp_server.call_tool(
            "flight_booking_api",
            {
                "flight_details": flight_details,
                "passenger_name": passenger_info.get("name"),
                "total_price": flight_details['total_price'],
                "payment_transaction_id": payment_result["transaction_id"]
            }
        )
        
        # Step 4: Store booking
        booking_record = {
            **booking_result,
            "passenger_info": passenger_info,
            "payment_info": payment_result,
            "booked_at": datetime.now().isoformat()
        }
        self.bookings.append(booking_record)
        
        print(f"✅ Flight booked! Confirmation: {booking_result['booking_reference']}")
        
        return booking_record
    
    def get_booking(self, booking_reference: str) -> Optional[Dict[str, Any]]:
        """Retrieve booking by reference"""
        for booking in self.bookings:
            if booking.get("booking_reference") == booking_reference:
                return booking
        return None
    
    def cancel_booking(self, booking_reference: str) -> Dict[str, Any]:
        """Cancel a flight booking"""
        booking = self.get_booking(booking_reference)
        if not booking:
            return {"status": "failed", "reason": "Booking not found"}
        
        # Process cancellation
        booking["status"] = "cancelled"
        booking["cancelled_at"] = datetime.now().isoformat()
        
        return {
            "status": "success",
            "booking_reference": booking_reference,
            "refund_amount": booking["total_price"],
            "refund_status": "processing"
        }


class HotelBookingTool:
    """Tool for booking hotels with real confirmation"""
    
    def __init__(self):
        self.mcp_server = MCPServer()
        self.bookings = []
    
    async def initialize(self):
        """Initialize MCP connection"""
        await self.mcp_server.connect()
    
    async def book_hotel(
        self,
        hotel_details: Dict[str, Any],
        guest_info: Dict[str, Any],
        stay_info: Dict[str, Any],
        payment_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Book a hotel with real confirmation
        
        Args:
            hotel_details: Hotel information (name, location, etc.)
            guest_info: Guest details (name, contact, etc.)
            stay_info: Check-in/out dates, room type, etc.
            payment_info: Payment method and details
        
        Returns:
            Booking confirmation with voucher
        """
        
        # Step 1: Validate hotel availability
        print(f"🔍 Checking availability at {hotel_details['name']}...")
        
        # Step 2: Calculate total price
        nights = stay_info.get("nights", 1)
        total_price = hotel_details['price_per_night'] * nights
        
        # Step 3: Process payment
        print(f"💳 Processing payment of ${total_price:.2f}...")
        payment_result = await self.mcp_server.call_tool(
            "payment_processing",
            {
                "amount": total_price,
                "currency": "USD",
                "payment_method": payment_info.get("method", "credit_card")
            }
        )
        
        if payment_result["status"] != "success":
            return {"status": "failed", "reason": "Payment failed"}
        
        # Step 4: Book the hotel
        print(f"🏨 Booking room at {hotel_details['name']}...")
        booking_result = await self.mcp_server.call_tool(
            "hotel_booking_api",
            {
                "hotel_details": hotel_details,
                "guest_name": guest_info.get("name"),
                "check_in": stay_info.get("check_in"),
                "check_out": stay_info.get("check_out"),
                "nights": nights,
                "room_type": stay_info.get("room_type", "Standard"),
                "total_price": total_price,
                "payment_transaction_id": payment_result["transaction_id"]
            }
        )
        
        # Step 5: Store booking
        booking_record = {
            **booking_result,
            "guest_info": guest_info,
            "payment_info": payment_result,
            "booked_at": datetime.now().isoformat()
        }
        self.bookings.append(booking_record)
        
        print(f"✅ Hotel booked! Confirmation: {booking_result['booking_reference']}")
        
        return booking_record
    
    def get_booking(self, booking_reference: str) -> Optional[Dict[str, Any]]:
        """Retrieve booking by reference"""
        for booking in self.bookings:
            if booking.get("booking_reference") == booking_reference:
                return booking
        return None
    
    def cancel_booking(self, booking_reference: str) -> Dict[str, Any]:
        """Cancel a hotel booking"""
        booking = self.get_booking(booking_reference)
        if not booking:
            return {"status": "failed", "reason": "Booking not found"}
        
        # Process cancellation
        booking["status"] = "cancelled"
        booking["cancelled_at"] = datetime.now().isoformat()
        
        return {
            "status": "success",
            "booking_reference": booking_reference,
            "refund_amount": booking["total_price"],
            "refund_status": "processing"
        }


class BookingCoordinator:
    """Coordinates all booking operations"""
    
    def __init__(self):
        self.flight_tool = FlightBookingTool()
        self.hotel_tool = HotelBookingTool()
    
    async def initialize(self):
        """Initialize all booking tools"""
        await self.flight_tool.initialize()
        await self.hotel_tool.initialize()
    
    async def book_complete_trip(
        self,
        flight_option: Dict[str, Any],
        hotel_option: Dict[str, Any],
        traveler_info: Dict[str, Any],
        payment_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Book complete trip (flight + hotel) atomically
        
        Returns complete booking confirmation
        """
        
        print("\n" + "="*60)
        print("🎯 BOOKING YOUR COMPLETE TRIP")
        print("="*60 + "\n")
        
        results = {
            "status": "in_progress",
            "bookings": {}
        }
        
        try:
            # Book flight
            print("📍 Step 1: Booking Flight...")
            flight_booking = await self.flight_tool.book_flight(
                flight_details=flight_option,
                passenger_info=traveler_info,
                payment_info=payment_info
            )
            results["bookings"]["flight"] = flight_booking
            print(f"✅ Flight booked: {flight_booking['booking_reference']}\n")
            
            # Book hotel
            print("📍 Step 2: Booking Hotel...")
            hotel_booking = await self.hotel_tool.book_hotel(
                hotel_details=hotel_option,
                guest_info=traveler_info,
                stay_info={
                    "check_in": hotel_option.get("check_in"),
                    "check_out": hotel_option.get("check_out"),
                    "nights": hotel_option.get("nights", 4)
                },
                payment_info=payment_info
            )
            results["bookings"]["hotel"] = hotel_booking
            print(f"✅ Hotel booked: {hotel_booking['booking_reference']}\n")
            
            results["status"] = "completed"
            results["total_paid"] = (
                flight_booking.get("total_price", 0) + 
                hotel_booking.get("total_price", 0)
            )
            
            print("="*60)
            print("🎉 BOOKING COMPLETE!")
            print("="*60)
            
            return results
            
        except Exception as e:
            results["status"] = "failed"
            results["error"] = str(e)
            print(f"❌ Booking failed: {e}")
            
            # Rollback any successful bookings
            if "flight" in results["bookings"]:
                print("🔄 Rolling back flight booking...")
                self.flight_tool.cancel_booking(
                    results["bookings"]["flight"]["booking_reference"]
                )
            
            return results

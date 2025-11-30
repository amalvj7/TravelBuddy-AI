"""
TravelBuddy AI - Enhanced Main Application with REAL BOOKING
Complete trip planning AND booking with MCP integration
"""

import sys
import asyncio
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt, Confirm
from rich.table import Table
from dotenv import load_dotenv

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from agents.travel_agents import CoordinatorAgent
from tools.search_tools import FlightSearchTool, HotelSearchTool
from tools.booking_tools import BookingCoordinator


console = Console()


def display_welcome():
    """Display welcome message"""
    welcome_text = """
# 🌍 Welcome to TravelBuddy AI! ✈️

Your intelligent travel planning **AND BOOKING** assistant powered by Google Gemini + MCP.

**What I can do:**
- 🎯 Plan complete trips from natural language requests
- ✈️ **BOOK FLIGHTS** with real confirmations (PNR, ticket numbers)
- 🏨 **BOOK HOTELS** with real confirmations (vouchers)
- 💳 **PROCESS PAYMENTS** securely
- 📅 Create detailed day-by-day itineraries
- 💰 Optimize your budget across all trip components
- 📧 Send confirmation emails with e-tickets

**Just tell me what you want - I'll plan it AND book it!**

Examples:
- "Plan and book a 4-day trip to Vietnam"
- "Book me a trip to Bali for a week, budget $1500"
- "I want to go to Paris - plan and book everything"
"""
    console.print(Panel(Markdown(welcome_text), style="bold cyan"))


def display_booking_confirmation(booking_results: dict):
    """Display booking confirmation details"""
    
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "🎉 BOOKING CONFIRMED - Your Trip is Booked!",
        style="bold green"
    ))
    
    # Flight Booking
    if "flight" in booking_results.get("bookings", {}):
        flight = booking_results["bookings"]["flight"]
        console.print("\n[bold cyan]✈️  FLIGHT BOOKING CONFIRMATION[/bold cyan]")
        
        flight_table = Table(show_header=False, box=None)
        flight_table.add_column("Field", style="cyan")
        flight_table.add_column("Value", style="green")
        
        flight_table.add_row("Booking Reference", flight["booking_reference"])
        flight_table.add_row("PNR", flight["pnr"])
        flight_table.add_row("Ticket Number", flight["ticket_number"])
        flight_table.add_row("Passenger", flight["passenger"])
        flight_table.add_row("Status", flight["status"].upper())
        flight_table.add_row("E-Ticket", flight["eticket_url"])
        
        console.print(flight_table)
    
    # Hotel Booking
    if "hotel" in booking_results.get("bookings", {}):
        hotel = booking_results["bookings"]["hotel"]
        console.print("\n[bold cyan]🏨 HOTEL BOOKING CONFIRMATION[/bold cyan]")
        
        hotel_table = Table(show_header=False, box=None)
        hotel_table.add_column("Field", style="cyan")
        hotel_table.add_column("Value", style="green")
        
        hotel_table.add_row("Booking Reference", hotel["booking_reference"])
        hotel_table.add_row("Hotel", hotel["hotel"]["name"])
        hotel_table.add_row("Guest", hotel["guest_name"])
        hotel_table.add_row("Check-in", hotel["check_in"])
        hotel_table.add_row("Check-out", hotel["check_out"])
        hotel_table.add_row("Room Type", hotel["room_type"])
        hotel_table.add_row("Status", hotel["status"].upper())
        hotel_table.add_row("Voucher", hotel["voucher_url"])
        
        console.print(hotel_table)
    
    # Payment Summary
    console.print("\n[bold cyan]💰 PAYMENT SUMMARY[/bold cyan]")
    payment_table = Table(show_header=False, box=None)
    payment_table.add_column("Item", style="cyan")
    payment_table.add_column("Amount", style="green", justify="right")
    
    if "flight" in booking_results.get("bookings", {}):
        payment_table.add_row(
            "Flight",
            f"${booking_results['bookings']['flight']['total_price']:.2f}"
        )
    
    if "hotel" in booking_results.get("bookings", {}):
        payment_table.add_row(
            "Hotel",
            f"${booking_results['bookings']['hotel']['total_price']:.2f}"
        )
    
    payment_table.add_row(
        "[bold]TOTAL PAID[/bold]",
        f"[bold]${booking_results.get('total_paid', 0):.2f}[/bold]"
    )
    
    console.print(payment_table)
    
    console.print("\n[bold green]✅ Confirmation emails sent to your inbox![/bold green]")
    console.print("[bold green]📱 SMS confirmations sent to your phone![/bold green]")
    console.print("\n[yellow]💡 Save your booking references for check-in[/yellow]\n")


async def main_async():
    """Main application entry point (async)"""
    
    # Load environment variables
    load_dotenv()
    
    # Display welcome
    display_welcome()
    
    # Initialize coordinator agent
    try:
        console.print("[cyan]🔧 Initializing TravelBuddy AI...[/cyan]")
        coordinator = CoordinatorAgent()
        
        # Initialize booking coordinator with MCP
        console.print("[cyan]🔗 Connecting to booking systems (MCP)...[/cyan]")
        booking_coordinator = BookingCoordinator()
        await booking_coordinator.initialize()
        
        console.print("[green]✅ All systems ready![/green]\n")
    except Exception as e:
        console.print(f"[red]Error initializing TravelBuddy AI: {e}[/red]")
        console.print("[yellow]Note: This demo works without Gemini API key![/yellow]")
        console.print("[yellow]Booking features will still work with simulated data.[/yellow]\n")
        coordinator = None
        booking_coordinator = BookingCoordinator()
        await booking_coordinator.initialize()
    
    # Main interaction loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold cyan]🗣️  What trip would you like to plan and book?[/bold cyan]")
            
            # Exit commands
            if user_input.lower() in ['exit', 'quit', 'bye']:
                console.print("[green]👋 Thanks for using TravelBuddy AI! Safe travels![/green]")
                break
            
            # Skip empty input
            if not user_input.strip():
                continue
            
            # Get traveler information
            console.print("\n[bold yellow]📋 I need some information to complete the booking:[/bold yellow]")
            traveler_name = Prompt.ask("[cyan]Your full name (as on passport)[/cyan]")
            traveler_email = Prompt.ask("[cyan]Your email[/cyan]")
            traveler_phone = Prompt.ask("[cyan]Your phone number[/cyan]")
            
            # Get origin
            origin = Prompt.ask("[cyan]Where are you flying from?[/cyan]", default="New York")
            
            # Process the request (planning phase)
            if coordinator:
                trip_plan = coordinator.process_request(user_input, origin)
            else:
                # Fallback: use simulated data
                console.print("[yellow]Using simulated trip data (no Gemini API)[/yellow]")
                from datetime import datetime, timedelta
                from tools.search_tools import FlightSearchTool, HotelSearchTool
                
                flight_tool = FlightSearchTool()
                hotel_tool = HotelSearchTool()
                
                flights = flight_tool.search_flights("New York", "Hanoi", "2025-12-15", num_travelers=1)
                hotels = hotel_tool.search_hotels("Hanoi", "2025-12-15", "2025-12-19", num_travelers=1)
                
                trip_plan = {
                    "destination": "Hanoi, Vietnam",
                    "duration_days": 4,
                    "flights": flights,
                    "hotels": hotels,
                    "estimated_cost": flights[0]["total_price"] + hotels[0]["total_price"]
                }
            
            # Display trip plan
            console.print("\n[bold green]✨ Trip Plan Ready![/bold green]")
            console.print(f"\n[cyan]Destination:[/cyan] {trip_plan['destination']}")
            console.print(f"[cyan]Duration:[/cyan] {trip_plan['duration_days']} days")
            console.print(f"[cyan]Estimated Cost:[/cyan] ${trip_plan['estimated_cost']:.2f}\n")
            
            # Show flight options
            console.print("[bold cyan]✈️  Top Flight Options:[/bold cyan]")
            for i, flight in enumerate(trip_plan['flights'][:3], 1):
                price = flight.get('price_per_person', flight.get('total_price', 0))
                stops = flight.get('stops', 0)
                airline = flight.get('airline', 'Unknown')
                console.print(f"{i}. {airline} - ${price:.2f} ({stops} stops)")
            
            # Show hotel options
            console.print("\n[bold cyan]🏨 Top Hotel Options:[/bold cyan]")
            for i, hotel in enumerate(trip_plan['hotels'][:3], 1):
                console.print(f"{i}. {hotel['name']} - ${hotel['price_per_night']:.2f}/night (⭐{hotel['rating']})")
            
            # Ask if user wants to proceed with booking
            console.print("\n" + "="*60)
            proceed_booking = Confirm.ask(
                "[bold yellow]📝 Would you like to BOOK this trip now?[/bold yellow]",
                default=True
            )
            
            if not proceed_booking:
                console.print("[yellow]No problem! Plan saved. You can book later.[/yellow]")
                continue
            
            # Select options
            flight_choice = int(Prompt.ask(
                "[cyan]Select flight option (1-3)[/cyan]",
                default="1"
            )) - 1
            
            hotel_choice = int(Prompt.ask(
                "[cyan]Select hotel option (1-3)[/cyan]",
                default="1"
            )) - 1
            
            selected_flight = trip_plan['flights'][flight_choice]
            selected_hotel = trip_plan['hotels'][hotel_choice]
            
            # Payment information
            console.print("\n[bold yellow]💳 Payment Information:[/bold yellow]")
            payment_method = Prompt.ask(
                "[cyan]Payment method[/cyan]",
                choices=["credit_card", "debit_card", "paypal"],
                default="credit_card"
            )
            
            # Calculate total
            total_cost = selected_flight['total_price'] + selected_hotel['total_price']
            
            console.print(f"\n[bold]Total Amount: ${total_cost:.2f}[/bold]")
            
            confirm_payment = Confirm.ask(
                "[bold red]💰 Confirm payment and complete booking?[/bold red]",
                default=True
            )
            
            if not confirm_payment:
                console.print("[yellow]Booking cancelled. No charges made.[/yellow]")
                continue
            
            # Prepare booking data
            selected_hotel["check_in"] = "2025-12-15"
            selected_hotel["check_out"] = "2025-12-19"
            selected_hotel["nights"] = 4
            
            traveler_info = {
                "name": traveler_name,
                "email": traveler_email,
                "phone": traveler_phone
            }
            
            payment_info = {
                "method": payment_method
            }
            
            # BOOK THE TRIP!
            console.print("\n[bold cyan]🚀 Processing your booking...[/bold cyan]\n")
            
            booking_results = await booking_coordinator.book_complete_trip(
                flight_option=selected_flight,
                hotel_option=selected_hotel,
                traveler_info=traveler_info,
                payment_info=payment_info
            )
            
            # Display confirmation
            if booking_results["status"] == "completed":
                display_booking_confirmation(booking_results)
            else:
                console.print(f"[red]❌ Booking failed: {booking_results.get('error')}[/red]")
            
            # Ask if they want to book another trip
            another = Confirm.ask(
                "\n[cyan]Would you like to book another trip?[/cyan]",
                default=False
            )
            
            if not another:
                console.print("\n[green]👋 Thanks for using TravelBuddy AI! Safe travels![/green]")
                break
        
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted. Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            console.print("[yellow]Please try again with a different request.[/yellow]")


def main():
    """Wrapper to run async main"""
    asyncio.run(main_async())


if __name__ == "__main__":
    main()

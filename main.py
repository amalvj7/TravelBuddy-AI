"""
TravelBuddy AI - Main Application
Interactive travel planning assistant with multi-agent architecture
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.table import Table
from dotenv import load_dotenv

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from agents.travel_agents import CoordinatorAgent
from tools.search_tools import FlightSearchTool, HotelSearchTool


console = Console()


def display_welcome():
    """Display welcome message"""
    welcome_text = """
# 🌍 Welcome to TravelBuddy AI! ✈️

Your intelligent travel planning assistant powered by Google Gemini.

**What I can do:**
- 🎯 Plan complete trips from natural language requests
- ✈️ Find the best flight options within your budget
- 🏨 Search for highly-rated hotels at great prices  
- 📅 Create detailed day-by-day itineraries
- 💰 Optimize your budget across all trip components
- 🎒 Provide packing lists and travel tips

**Just tell me what you want!**

Examples:
- "Plan a 4-day trip to Vietnam"
- "I want to go to Bali for a week, budget $1500"
- "Romantic getaway to Paris for 5 days in spring"
"""
    console.print(Panel(Markdown(welcome_text), style="bold cyan"))


def display_trip_plan(trip_plan: dict):
    """Display formatted trip plan"""
    
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        f"🎉 Your {trip_plan['duration_days']}-Day Trip to {trip_plan['destination']}",
        style="bold green"
    ))
    
    # Budget summary
    console.print("\n[bold cyan]💰 Budget Summary[/bold cyan]")
    budget_table = Table(show_header=True, header_style="bold magenta")
    budget_table.add_column("Category")
    budget_table.add_column("Cost", justify="right")
    
    if trip_plan.get('flights'):
        flight_cost = trip_plan['flights'][0]['total_price']
        budget_table.add_row("Flights", f"${flight_cost:.2f}")
    
    if trip_plan.get('hotels'):
        hotel_cost = trip_plan['hotels'][0]['price_per_night'] * trip_plan['duration_days']
        budget_table.add_row("Accommodation", f"${hotel_cost:.2f}")
    
    activities_cost = sum(day['estimated_cost'] for day in trip_plan.get('itinerary', []))
    if activities_cost > 0:
        budget_table.add_row("Activities & Food", f"${activities_cost:.2f}")
    
    budget_table.add_row("[bold]Total Estimated Cost[/bold]", f"[bold]${trip_plan['estimated_cost']:.2f}[/bold]")
    
    if trip_plan.get('total_budget'):
        remaining = trip_plan['total_budget'] - trip_plan['estimated_cost']
        color = "green" if remaining >= 0 else "red"
        budget_table.add_row(f"[{color}]Budget Remaining[/{color}]", f"[{color}]${remaining:.2f}[/{color}]")
    
    console.print(budget_table)
    
    # Flights
    if trip_plan.get('flights'):
        console.print("\n[bold cyan]✈️  Flight Options[/bold cyan]")
        flight_tool = FlightSearchTool()
        flights_formatted = flight_tool.format_flight_results(trip_plan['flights'][:3])
        console.print(Markdown(flights_formatted))
    
    # Hotels
    if trip_plan.get('hotels'):
        console.print("[bold cyan]🏨 Hotel Options[/bold cyan]")
        hotel_tool = HotelSearchTool()
        hotels_formatted = hotel_tool.format_hotel_results(trip_plan['hotels'][:3])
        console.print(Markdown(hotels_formatted))
    
    # Itinerary
    if trip_plan.get('itinerary'):
        console.print("[bold cyan]📅 Daily Itinerary[/bold cyan]\n")
        for day in trip_plan['itinerary']:
            console.print(f"[bold yellow]Day {day['day_number']}[/bold yellow]")
            
            for activity in day.get('activities', []):
                console.print(f"  • {activity['name']} - {activity['category']}")
                console.print(f"    ⏱️  {activity['estimated_duration']} | 💵 ${activity['estimated_cost']:.2f}")
            
            if day.get('meals'):
                console.print(f"  🍽️  Meals: {', '.join(day['meals'])}")
            
            if day.get('notes'):
                console.print(f"  💡 {day['notes']}")
            
            console.print()
    
    console.print("[bold green]✨ Your trip plan is ready! Happy travels! ✨[/bold green]\n")


def main():
    """Main application entry point"""
    
    # Load environment variables
    load_dotenv()
    
    # Display welcome
    display_welcome()
    
    # Initialize coordinator agent
    try:
        coordinator = CoordinatorAgent()
    except Exception as e:
        console.print(f"[red]Error initializing TravelBuddy AI: {e}[/red]")
        console.print("[yellow]Please make sure you have set your GEMINI_API_KEY in .env file[/yellow]")
        return
    
    # Main interaction loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold cyan]🗣️  What trip would you like to plan?[/bold cyan]")
            
            # Exit commands
            if user_input.lower() in ['exit', 'quit', 'bye']:
                console.print("[green]👋 Thanks for using TravelBuddy AI! Safe travels![/green]")
                break
            
            # Skip empty input
            if not user_input.strip():
                continue
            
            # Get origin (optional enhancement)
            origin = Prompt.ask(
                "[cyan]Where are you flying from?[/cyan]",
                default="New York"
            )
            
            # Process the request
            trip_plan = coordinator.process_request(user_input, origin)
            
            # Display results
            display_trip_plan(trip_plan)
            
            # Ask if they want to plan another trip
            another = Prompt.ask(
                "[cyan]Would you like to plan another trip?[/cyan]",
                choices=["yes", "no"],
                default="no"
            )
            
            if another.lower() != "yes":
                console.print("[green]👋 Thanks for using TravelBuddy AI! Safe travels![/green]")
                break
        
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted. Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            console.print("[yellow]Please try again with a different request.[/yellow]")


if __name__ == "__main__":
    main()

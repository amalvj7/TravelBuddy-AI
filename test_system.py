"""
TravelBuddy AI - Test Script
Quick test to verify all components work correctly
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from rich.console import Console
from rich.panel import Panel

console = Console()


def test_imports():
    """Test that all modules can be imported"""
    console.print("[cyan]Testing imports...[/cyan]")
    
    try:
        from agents.travel_agents import CoordinatorAgent
        from agents.schemas import TripRequest
        from tools.search_tools import FlightSearchTool, HotelSearchTool
        from tools.database import TripDatabase
        from config.settings import settings
        console.print("[green]✓ All imports successful[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Import failed: {e}[/red]")
        return False


def test_database():
    """Test database initialization"""
    console.print("\n[cyan]Testing database...[/cyan]")
    
    try:
        from tools.database import TripDatabase
        db = TripDatabase("data/test.db")
        console.print("[green]✓ Database initialized successfully[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Database test failed: {e}[/red]")
        return False


def test_search_tools():
    """Test search tools"""
    console.print("\n[cyan]Testing search tools...[/cyan]")
    
    try:
        from tools.search_tools import FlightSearchTool, HotelSearchTool
        
        # Test flight search
        flight_tool = FlightSearchTool()
        flights = flight_tool.search_flights(
            origin="New York",
            destination="Hanoi",
            departure_date="2025-12-15",
            num_travelers=1
        )
        console.print(f"[green]✓ Flight search returned {len(flights)} results[/green]")
        
        # Test hotel search
        hotel_tool = HotelSearchTool()
        hotels = hotel_tool.search_hotels(
            destination="Hanoi",
            check_in="2025-12-15",
            check_out="2025-12-19",
            num_travelers=1
        )
        console.print(f"[green]✓ Hotel search returned {len(hotels)} results[/green]")
        
        return True
    except Exception as e:
        console.print(f"[red]✗ Search tools test failed: {e}[/red]")
        return False


def test_schemas():
    """Test Pydantic schemas"""
    console.print("\n[cyan]Testing data schemas...[/cyan]")
    
    try:
        from agents.schemas import TripRequest, FlightOption, HotelOption
        from datetime import date
        
        # Test TripRequest
        trip = TripRequest(
            destination="Hanoi, Vietnam",
            duration_days=4,
            budget=1500.0,
            num_travelers=1
        )
        console.print(f"[green]✓ TripRequest schema validated[/green]")
        
        # Test FlightOption
        flight = FlightOption(
            airline="Vietnam Airlines",
            departure_time="2025-12-15 08:00",
            arrival_time="2025-12-15 14:30",
            duration="6h 30m",
            price=450.0,
            stops=0
        )
        console.print(f"[green]✓ FlightOption schema validated[/green]")
        
        return True
    except Exception as e:
        console.print(f"[red]✗ Schema test failed: {e}[/red]")
        return False


def test_gemini_connection():
    """Test Gemini API connection (requires API key)"""
    console.print("\n[cyan]Testing Gemini API connection...[/cyan]")
    
    try:
        from config.settings import settings
        import google.generativeai as genai
        
        if not settings.gemini_api_key or settings.gemini_api_key == "your_gemini_api_key_here":
            console.print("[yellow]⚠ Gemini API key not configured (set in .env file)[/yellow]")
            return False
        
        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Simple test
        response = model.generate_content("Say 'Hello from TravelBuddy AI!'")
        console.print(f"[green]✓ Gemini API connected: {response.text[:50]}...[/green]")
        return True
        
    except Exception as e:
        console.print(f"[red]✗ Gemini API test failed: {e}[/red]")
        console.print("[yellow]Make sure GEMINI_API_KEY is set in .env file[/yellow]")
        return False


def run_all_tests():
    """Run all tests"""
    console.print(Panel.fit("🧪 TravelBuddy AI - System Tests", style="bold blue"))
    
    results = {
        "Imports": test_imports(),
        "Database": test_database(),
        "Search Tools": test_search_tools(),
        "Data Schemas": test_schemas(),
        "Gemini API": test_gemini_connection()
    }
    
    # Summary
    console.print("\n" + "="*60)
    console.print(Panel.fit("📊 Test Results Summary", style="bold magenta"))
    
    for test_name, passed in results.items():
        status = "[green]✓ PASSED[/green]" if passed else "[red]✗ FAILED[/red]"
        console.print(f"{test_name:.<40} {status}")
    
    total = len(results)
    passed = sum(results.values())
    
    console.print(f"\n[bold]Total: {passed}/{total} tests passed[/bold]")
    
    if passed == total:
        console.print(Panel.fit(
            "🎉 All tests passed! TravelBuddy AI is ready to use!",
            style="bold green"
        ))
        console.print("\n[cyan]Run 'python main.py' to start the application[/cyan]")
    else:
        console.print(Panel.fit(
            "⚠ Some tests failed. Please check the errors above.",
            style="bold yellow"
        ))
        if not results["Gemini API"]:
            console.print("\n[yellow]💡 Tip: Make sure to set GEMINI_API_KEY in .env file[/yellow]")


if __name__ == "__main__":
    run_all_tests()

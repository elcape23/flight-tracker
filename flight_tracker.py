import os
import time
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import asyncio
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

class FlightTracker:
    def __init__(self, config_path='config.json'):
        """Initialize the flight tracker with configuration"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.email_password = os.getenv('EMAIL_PASSWORD')
        
    async def search_google_flights(self, route: Dict) -> List[Dict]:
        """Scrape Google Flights for flight information"""
        print(f"  🔍 Searching Google Flights for {route['name']}...")
        
        flights = []
        
        # Try both airport options if available
        origins = [route['origin']]
        if 'alternative_origins' in route:
            origins.extend(route['alternative_origins'])
        
        destinations = [route['destination']]
        if 'alternative_destinations' in route:
            destinations.extend(route['alternative_destinations'])
        
        for origin in origins:
            for destination in destinations:
                try:
                    route_flights = await self._scrape_route(origin, destination, route)
                    flights.extend(route_flights)
                    await asyncio.sleep(2)  # Be nice to Google
                except Exception as e:
                    print(f"    ⚠️  Error searching {origin}-{destination}: {str(e)[:100]}")
        
        return flights
    
    async def _scrape_route(self, origin: str, destination: str, route: Dict) -> List[Dict]:
        """Scrape a specific route on Google Flights"""
        flights = []
        
        # Build Google Flights URL
        url = f"https://www.google.com/travel/flights?q=flights%20from%20{origin}%20to%20{destination}%20on%20{route['date']}"
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = await context.new_page()
            
            try:
                # Navigate to Google Flights
                await page.goto(url, wait_until='networkidle', timeout=30000)
                
                # Wait for results to load
                await asyncio.sleep(5)
                
                # Look for "Best departing flights" section
                flight_cards = await page.query_selector_all('[jsname="IWWJNc"]')
                
                if not flight_cards:
                    print(f"    ℹ️  No flights found for {origin}-{destination}")
                    await browser.close()
                    return []
                
                print(f"    ✓ Found {len(flight_cards)} flight options for {origin}-{destination}")
                
                for card in flight_cards[:10]:  # Process top 10 results
                    try:
                        flight_data = await self._extract_flight_data(card, origin, destination, route)
                        if flight_data:
                            flights.append(flight_data)
                    except Exception as e:
                        continue
                
            except PlaywrightTimeout:
                print(f"    ⏱️  Timeout loading {origin}-{destination}")
            except Exception as e:
                print(f"    ❌ Error: {str(e)[:100]}")
            finally:
                await browser.close()
        
        return flights
    
    async def _extract_flight_data(self, card, origin: str, destination: str, route: Dict) -> Optional[Dict]:
        """Extract flight information from a result card"""
        try:
            # Extract price
            price_text = await card.text_content()
            
            # Look for price patterns (USD, ARS, etc.)
            import re
            price_match = re.search(r'\$?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', price_text)
            if not price_match:
                return None
            
            price_str = price_match.group(1).replace(',', '')
            price = float(price_str)
            
            # Extract time information
            times = await card.query_selector_all('[class*="time"]')
            departure_time = None
            arrival_time = None
            
            if len(times) >= 2:
                departure_time = await times[0].text_content()
                arrival_time = await times[1].text_content()
            
            # Extract airline
            airline_elem = await card.query_selector('[class*="airline"]')
            airline = await airline_elem.text_content() if airline_elem else "Unknown"
            
            # Extract duration
            duration_elem = await card.query_selector('[class*="duration"]')
            duration = await duration_elem.text_content() if duration_elem else "Unknown"
            
            # Check if it's a direct flight
            stops_elem = await card.query_selector('[class*="stop"]')
            stops_text = await stops_elem.text_content() if stops_elem else ""
            is_direct = "nonstop" in stops_text.lower() or "direct" in stops_text.lower()
            
            return {
                'origin': origin,
                'destination': destination,
                'price': price,
                'currency': 'USD',  # Google Flights usually shows USD
                'departure_time': departure_time,
                'arrival_time': arrival_time,
                'airline': airline.strip(),
                'duration': duration.strip(),
                'is_direct': is_direct,
                'stops': stops_text.strip(),
                'raw_text': price_text[:200]  # For debugging
            }
            
        except Exception as e:
            return None
    
    def filter_flights(self, flights: List[Dict], route: Dict) -> List[Dict]:
        """Filter flights based on user criteria"""
        filtered = []
        
        for flight in flights:
            try:
                # Check price
                if flight['price'] > route['max_price']:
                    continue
                
                # Check if direct flight only
                if self.config['direct_flights_only'] and not flight['is_direct']:
                    continue
                
                # Check airline exclusions
                airline_lower = flight['airline'].lower()
                excluded = False
                for excluded_code in self.config['excluded_airlines']:
                    if excluded_code.lower() in airline_lower or self._get_airline_name(excluded_code).lower() in airline_lower:
                        excluded = True
                        break
                
                if excluded:
                    continue
                
                # Check departure time (before afternoon = before 12:00 PM)
                if flight['departure_time']:
                    try:
                        # Extract hour from time string (e.g., "9:30 AM" or "11:45")
                        time_str = flight['departure_time'].strip()
                        
                        if 'PM' in time_str.upper():
                            hour = int(time_str.split(':')[0])
                            if hour != 12:  # 12 PM is noon, which is acceptable
                                continue
                        elif 'AM' in time_str.upper():
                            hour = int(time_str.split(':')[0])
                            if hour == 12:  # 12 AM is midnight
                                continue
                        else:
                            # 24-hour format
                            hour = int(time_str.split(':')[0])
                            if hour >= 12:
                                continue
                    except:
                        pass  # If we can't parse time, include it anyway
                
                filtered.append(flight)
                
            except Exception as e:
                print(f"    ⚠️  Error filtering flight: {e}")
                continue
        
        return filtered
    
    def _get_airline_name(self, code: str) -> str:
        """Convert airline code to name"""
        airline_codes = {
            'AR': 'Aerolíneas Argentinas',
            'LA': 'LATAM',
            'G3': 'GOL',
            'JJ': 'LATAM Brasil',
            'FO': 'Flybondi',
            'WJ': 'JetSmart',
            'AV': 'Avianca',
            'CM': 'Copa Airlines',
            'UA': 'United',
            'AA': 'American Airlines',
            'DL': 'Delta'
        }
        return airline_codes.get(code, code)
    
    def send_email_alert(self, route: Dict, flights: List[Dict]):
        """Send email notification for price alerts"""
        if not flights:
            return
        
        min_price = min(f['price'] for f in flights)
        subject = f"✈️ Flight Alert: {route['name']} - Prices from ${min_price:.2f}"
        
        # Build email body
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #2563eb;">🎉 Great News! Flights Found Below Your Target Price</h2>
            
            <div style="background-color: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #1f2937;">Route: {route['name']}</h3>
                <p><strong>Date:</strong> {route['date']}</p>
                <p><strong>Target Price:</strong> ${route['max_price']} USD</p>
                <p><strong>Best Price Found:</strong> <span style="color: #059669; font-size: 24px; font-weight: bold;">${min_price:.2f}</span></p>
                <p><strong>Flights Found:</strong> {len(flights)}</p>
            </div>
            
            <h3 style="color: #1f2937;">Available Flights:</h3>
        """
        
        # Sort by price
        flights_sorted = sorted(flights, key=lambda x: x['price'])
        
        for i, flight in enumerate(flights_sorted[:5], 1):  # Show top 5 flights
            stops_info = "Direct Flight ✈️" if flight['is_direct'] else flight['stops']
            
            body += f"""
            <div style="border: 1px solid #e5e7eb; border-radius: 8px; padding: 15px; margin: 15px 0; background-color: white;">
                <h4 style="margin-top: 0; color: #059669;">Option {i}: ${flight['price']:.2f} {flight['currency']}</h4>
                <p><strong>Route:</strong> {flight['origin']} → {flight['destination']}</p>
                <p><strong>Airline:</strong> {flight['airline']}</p>
                <p><strong>Departure:</strong> {flight['departure_time'] or 'N/A'}</p>
                <p><strong>Arrival:</strong> {flight['arrival_time'] or 'N/A'}</p>
                <p><strong>Duration:</strong> {flight['duration']}</p>
                <p><strong>Stops:</strong> {stops_info}</p>
            </div>
            """
        
        # Add search link
        search_url = f"https://www.google.com/travel/flights?q=flights%20from%20{route['origin']}%20to%20{route['destination']}%20on%20{route['date']}"
        
        body += f"""
            <div style="margin: 30px 0; text-align: center;">
                <a href="{search_url}" 
                   style="background-color: #2563eb; color: white; padding: 12px 24px; 
                          text-decoration: none; border-radius: 6px; display: inline-block;">
                    Search on Google Flights
                </a>
            </div>
            
            <p style="color: #6b7280; font-size: 12px; margin-top: 30px;">
                This is an automated alert from your Flight Price Tracker.<br>
                Prices may change quickly. Book soon to secure these rates!
            </p>
        </body>
        </html>
        """
        
        # Send email
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.config['email_from']
            msg['To'] = self.config['email_to']
            
            html_part = MIMEText(body, 'html')
            msg.attach(html_part)
            
            # Using Gmail SMTP
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(self.config['email_from'], self.email_password)
                server.send_message(msg)
            
            print(f"  ✅ Email sent! {len(flights)} flights found, lowest price: ${min_price:.2f}")
        except Exception as e:
            print(f"  ❌ Error sending email: {e}")
    
    async def check_route(self, route: Dict):
        """Check a single route for flights"""
        print(f"\n📍 Checking: {route['name']}")
        print(f"   Date: {route['date']} | Max Price: ${route['max_price']}")
        
        # Search flights
        flights = await self.search_google_flights(route)
        
        if not flights:
            print(f"  ℹ️  No flights found or unable to scrape")
            return
        
        # Filter flights
        filtered_flights = self.filter_flights(flights, route)
        
        print(f"  📊 Found {len(flights)} total flights")
        print(f"  ✓ {len(filtered_flights)} match your criteria")
        
        if filtered_flights:
            # Send alert
            self.send_email_alert(route, filtered_flights)
            # Log alert
            self.log_alert(route, filtered_flights)
        else:
            print(f"  💰 All flights above ${route['max_price']} or don't match filters")
    
    async def check_all_routes(self):
        """Check all configured routes for price alerts"""
        print(f"\n{'='*70}")
        print(f"🔍 Flight Check Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}")
        
        for route in self.config['routes']:
            await self.check_route(route)
            await asyncio.sleep(3)  # Delay between routes
    
    def log_alert(self, route: Dict, flights: List[Dict]):
        """Log alerts to file"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'route': route['name'],
            'flights_found': len(flights),
            'min_price': min(f['price'] for f in flights),
            'max_price': max(f['price'] for f in flights),
            'flights': [
                {
                    'price': f['price'],
                    'airline': f['airline'],
                    'departure': f['departure_time']
                } for f in flights[:3]  # Log top 3
            ]
        }
        
        try:
            with open('alerts_log.json', 'a') as f:
                f.write(json.dumps(log_entry, indent=2) + '\n')
        except Exception as e:
            print(f"  ⚠️  Error logging: {e}")
    
    async def run(self):
        """Main loop to check flights periodically"""
        print("🚀 Flight Tracker Started!")
        print(f"📧 Email alerts: {self.config['email_to']}")
        print(f"⏰ Check interval: every {self.config['check_interval_hours']} hours")
        print(f"📋 Monitoring {len(self.config['routes'])} routes:")
        for route in self.config['routes']:
            print(f"   • {route['name']} ({route['date']}) - max ${route['max_price']}")
        
        while True:
            try:
                await self.check_all_routes()
                
                # Wait for next check
                next_check = datetime.now() + timedelta(hours=self.config['check_interval_hours'])
                print(f"\n💤 Sleeping until {next_check.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"{'='*70}\n")
                
                await asyncio.sleep(self.config['check_interval_hours'] * 3600)
                
            except KeyboardInterrupt:
                print("\n\n👋 Flight Tracker stopped by user")
                break
            except Exception as e:
                print(f"\n❌ Error in main loop: {e}")
                print("Retrying in 10 minutes...")
                await asyncio.sleep(600)

async def main():
    tracker = FlightTracker()
    await tracker.run()

if __name__ == "__main__":
    asyncio.run(main())

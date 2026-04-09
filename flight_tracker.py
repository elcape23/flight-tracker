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
import re

class FlightTracker:
    def __init__(self, config_path='config.json'):
        """Initialize the flight tracker with configuration"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.email_password = os.getenv('EMAIL_PASSWORD')
        # Approximate ARS to USD conversion (update if needed)
        self.ars_to_usd_rate = 1000  # 1000 ARS ≈ 1 USD (approximate)
        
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
                    await asyncio.sleep(3)  # Be nice to Google
                except Exception as e:
                    print(f"    ⚠️  Error searching {origin}-{destination}: {str(e)[:100]}")
        
        return flights
    
    async def _scrape_route(self, origin: str, destination: str, route: Dict) -> List[Dict]:
        """Scrape a specific route on Google Flights"""
        flights = []
        
        # Build Google Flights URL - use .com.ar for Argentine searches
        url = f"https://www.google.com/travel/flights?q=flights%20from%20{origin}%20to%20{destination}%20on%20{route['date']}&hl=es-AR"
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                locale='es-AR',  # Argentina locale
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = await context.new_page()
            
            try:
                print(f"    → Loading {origin}-{destination}...")
                # Navigate to Google Flights
                await page.goto(url, wait_until='networkidle', timeout=45000)
                
                # Wait for results to load
                await asyncio.sleep(8)
                
                # Get all text content from the page
                page_text = await page.content()
                
                # Try multiple selectors for flight results
                selectors = [
                    'li[class*="pIav"]',  # Common Google Flights flight card
                    'div[jsname="IWWJNc"]',
                    'li.pIav',
                    'div[role="listitem"]'
                ]
                
                flight_elements = []
                for selector in selectors:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        flight_elements = elements
                        print(f"    ✓ Found {len(elements)} results using selector: {selector}")
                        break
                
                if not flight_elements:
                    # Try to extract from raw text as fallback
                    print(f"    ⚠️  No flight cards found, trying text extraction...")
                    flights_from_text = self._extract_from_text(page_text, origin, destination)
                    await browser.close()
                    return flights_from_text
                
                print(f"    ✓ Processing {len(flight_elements)} flight options")
                
                for element in flight_elements[:15]:  # Process top 15 results
                    try:
                        text = await element.inner_text()
                        flight_data = self._parse_flight_text(text, origin, destination, route)
                        if flight_data:
                            flights.append(flight_data)
                    except Exception as e:
                        continue
                
            except PlaywrightTimeout:
                print(f"    ⏱️  Timeout loading {origin}-{destination}")
            except Exception as e:
                print(f"    ❌ Error: {str(e)[:150]}")
            finally:
                await browser.close()
        
        print(f"    ✓ Extracted {len(flights)} flights from {origin}-{destination}")
        return flights
    
    def _extract_from_text(self, html_content: str, origin: str, destination: str) -> List[Dict]:
        """Extract flight data from raw HTML text as fallback"""
        flights = []
        
        # Look for ARS prices (e.g., "$ 40.000" or "$40000" or "ARS 40,000")
        ars_pattern = r'\$?\s*(\d{1,3}(?:[.,]\d{3})*)\s*(?:ARS|pesos)?'
        matches = re.findall(ars_pattern, html_content)
        
        for match in matches[:5]:  # Take first 5 prices found
            try:
                # Clean the price string
                price_str = match.replace('.', '').replace(',', '')
                price_ars = float(price_str)
                
                # Convert to USD
                price_usd = price_ars / self.ars_to_usd_rate
                
                if price_ars > 10000:  # Likely a valid flight price in ARS
                    flights.append({
                        'origin': origin,
                        'destination': destination,
                        'price': price_usd,
                        'price_ars': price_ars,
                        'currency': 'USD',
                        'departure_time': 'Unknown',
                        'arrival_time': 'Unknown',
                        'airline': 'Unknown',
                        'duration': 'Unknown',
                        'is_direct': True,  # Assume direct
                        'stops': 'Unknown',
                        'source': 'text_extraction'
                    })
            except:
                continue
        
        return flights
    
    def _parse_flight_text(self, text: str, origin: str, destination: str, route: Dict) -> Optional[Dict]:
        """Parse flight information from element text"""
        try:
            # Look for price in ARS (Argentine Pesos)
            # Patterns: "$ 40.000", "$40000", "ARS 40,000"
            ars_patterns = [
                r'\$\s*(\d{1,3}(?:\.\d{3})+)',  # $ 40.000
                r'\$(\d{4,6})',  # $40000
                r'ARS\s*(\d{1,3}(?:[.,]\d{3})+)',  # ARS 40,000
                r'(\d{1,3}(?:\.\d{3})+)\s*(?:pesos|ARS)',  # 40.000 pesos
            ]
            
            price_ars = None
            for pattern in ars_patterns:
                match = re.search(pattern, text)
                if match:
                    price_str = match.group(1).replace('.', '').replace(',', '')
                    price_ars = float(price_str)
                    break
            
            if not price_ars:
                # Try USD pattern as fallback
                usd_match = re.search(r'US?\$\s*(\d+)', text)
                if usd_match:
                    price_usd = float(usd_match.group(1))
                    price_ars = price_usd * self.ars_to_usd_rate
                else:
                    return None
            
            # Convert ARS to USD
            price_usd = price_ars / self.ars_to_usd_rate
            
            # Extract airline
            airlines = ['JetSmart', 'Flybondi', 'Aerolíneas Argentinas', 'LATAM', 'GOL', 'Avianca']
            airline = 'Unknown'
            for carrier in airlines:
                if carrier.lower() in text.lower():
                    airline = carrier
                    break
            
            # Extract times (look for HH:MM pattern)
            times = re.findall(r'(\d{1,2}:\d{2})', text)
            departure_time = times[0] if len(times) > 0 else 'Unknown'
            arrival_time = times[1] if len(times) > 1 else 'Unknown'
            
            # Check if direct
            is_direct = 'escala' not in text.lower() and 'parada' not in text.lower() and 'stop' not in text.lower()
            stops = 'Directo' if is_direct else 'Con escalas'
            
            # Extract duration
            duration_match = re.search(r'(\d+)\s*h\s*(\d+)?\s*m', text)
            if duration_match:
                hours = duration_match.group(1)
                mins = duration_match.group(2) or '0'
                duration = f"{hours}h {mins}m"
            else:
                duration = 'Unknown'
            
            return {
                'origin': origin,
                'destination': destination,
                'price': price_usd,
                'price_ars': price_ars,
                'currency': 'USD',
                'departure_time': departure_time,
                'arrival_time': arrival_time,
                'airline': airline,
                'duration': duration,
                'is_direct': is_direct,
                'stops': stops,
                'raw_text': text[:300]
            }
            
        except Exception as e:
            return None
    
    def filter_flights(self, flights: List[Dict], route: Dict) -> List[Dict]:
        """Filter flights based on user criteria"""
        filtered = []
        
        for flight in flights:
            try:
                # Check price (in USD)
                if flight['price'] > route['max_price']:
                    continue
                
                # Check if direct flight only
                if self.config.get('direct_flights_only') and not flight['is_direct']:
                    continue
                
                # Check airline exclusions
                airline_lower = flight['airline'].lower()
                excluded = False
                
                for excluded_code in self.config.get('excluded_airlines', []):
                    airline_name = self._get_airline_name(excluded_code).lower()
                    if excluded_code.lower() in airline_lower or airline_name in airline_lower:
                        excluded = True
                        break
                
                if excluded:
                    continue
                
                # Check departure time (before afternoon = before 12:00 PM)
                if self.config.get('departure_time_filter') == 'before_afternoon':
                    if flight['departure_time'] and flight['departure_time'] != 'Unknown':
                        try:
                            hour = int(flight['departure_time'].split(':')[0])
                            if hour >= 12:
                                continue
                        except:
                            pass  # If can't parse, include it anyway
                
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
        
        if not self.email_password:
            print(f"  ⚠️  EMAIL_PASSWORD not set - skipping email notification")
            print(f"  💡 {len(flights)} flights found but can't send email!")
            return
        
        min_price = min(f['price'] for f in flights)
        min_price_ars = min(f.get('price_ars', 0) for f in flights)
        
        subject = f"✈️ ¡Vuelo Barato! {route['name']} - Desde ${min_price:.0f} USD (ARS {min_price_ars:,.0f})"
        
        # Build email body
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #2563eb;">🎉 ¡Vuelos Encontrados Bajo Tu Precio Objetivo!</h2>
            
            <div style="background-color: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #1f2937;">Ruta: {route['name']}</h3>
                <p><strong>Fecha:</strong> {route['date']}</p>
                <p><strong>Precio Máximo:</strong> ${route['max_price']} USD</p>
                <p><strong>Mejor Precio:</strong> <span style="color: #059669; font-size: 24px; font-weight: bold;">${min_price:.0f} USD</span> (ARS {min_price_ars:,.0f})</p>
                <p><strong>Vuelos Encontrados:</strong> {len(flights)}</p>
            </div>
            
            <h3 style="color: #1f2937;">Vuelos Disponibles:</h3>
        """
        
        # Sort by price
        flights_sorted = sorted(flights, key=lambda x: x['price'])
        
        for i, flight in enumerate(flights_sorted[:5], 1):
            stops_info = "✈️ Vuelo Directo" if flight['is_direct'] else flight['stops']
            price_ars_display = f"ARS {flight.get('price_ars', 0):,.0f}" if 'price_ars' in flight else 'N/A'
            
            body += f"""
            <div style="border: 1px solid #e5e7eb; border-radius: 8px; padding: 15px; margin: 15px 0; background-color: white;">
                <h4 style="margin-top: 0; color: #059669;">Opción {i}: ${flight['price']:.0f} USD ({price_ars_display})</h4>
                <p><strong>Ruta:</strong> {flight['origin']} → {flight['destination']}</p>
                <p><strong>Aerolínea:</strong> {flight['airline']}</p>
                <p><strong>Salida:</strong> {flight['departure_time']}</p>
                <p><strong>Llegada:</strong> {flight['arrival_time']}</p>
                <p><strong>Duración:</strong> {flight['duration']}</p>
                <p><strong>Tipo:</strong> {stops_info}</p>
            </div>
            """
        
        # Add search link
        search_url = f"https://www.google.com/travel/flights?q=flights%20from%20{route['origin']}%20to%20{route['destination']}%20on%20{route['date']}&hl=es-AR"
        
        body += f"""
            <div style="margin: 30px 0; text-align: center;">
                <a href="{search_url}" 
                   style="background-color: #2563eb; color: white; padding: 12px 24px; 
                          text-decoration: none; border-radius: 6px; display: inline-block;">
                    Buscar en Google Flights
                </a>
            </div>
            
            <p style="color: #6b7280; font-size: 12px; margin-top: 30px;">
                Esta es una alerta automática de tu Flight Price Tracker.<br>
                ¡Los precios pueden cambiar rápido! Reserva pronto para asegurar estas tarifas.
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
            
            print(f"  ✅ Email enviado! {len(flights)} vuelos, precio más bajo: ${min_price:.0f} USD (ARS {min_price_ars:,.0f})")
        except Exception as e:
            print(f"  ❌ Error enviando email: {e}")
    
    async def check_route(self, route: Dict):
        """Check a single route for flights"""
        print(f"\n📍 Verificando: {route['name']}")
        print(f"   Fecha: {route['date']} | Precio Máximo: ${route['max_price']} USD")
        
        # Search flights
        flights = await self.search_google_flights(route)
        
        if not flights:
            print(f"  ℹ️  No se encontraron vuelos o no se pudo extraer información")
            return
        
        # Filter flights
        filtered_flights = self.filter_flights(flights, route)
        
        print(f"  📊 Se encontraron {len(flights)} vuelos en total")
        print(f"  ✓ {len(filtered_flights)} cumplen tus criterios")
        
        if filtered_flights:
            # Show summary
            for f in filtered_flights[:3]:
                print(f"     💰 {f['airline']}: ${f['price']:.0f} USD (ARS {f.get('price_ars', 0):,.0f}) - {f['departure_time']}")
            
            # Send alert
            self.send_email_alert(route, filtered_flights)
            # Log alert
            self.log_alert(route, filtered_flights)
        else:
            if flights:
                min_price = min(f['price'] for f in flights)
                print(f"  💰 Todos los vuelos están por encima de ${route['max_price']} USD (mínimo encontrado: ${min_price:.0f})")
    
    async def check_all_routes(self):
        """Check all configured routes for price alerts"""
        print(f"\n{'='*70}")
        print(f"🔍 Búsqueda de Vuelos Iniciada: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}")
        
        for route in self.config['routes']:
            await self.check_route(route)
            await asyncio.sleep(5)  # Delay between routes
    
    def log_alert(self, route: Dict, flights: List[Dict]):
        """Log alerts to file"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'route': route['name'],
            'flights_found': len(flights),
            'min_price_usd': min(f['price'] for f in flights),
            'min_price_ars': min(f.get('price_ars', 0) for f in flights),
            'max_price_usd': max(f['price'] for f in flights),
            'flights': [
                {
                    'price_usd': f['price'],
                    'price_ars': f.get('price_ars'),
                    'airline': f['airline'],
                    'departure': f['departure_time']
                } for f in flights[:5]
            ]
        }
        
        try:
            with open('alerts_log.json', 'a') as f:
                f.write(json.dumps(log_entry, indent=2) + '\n')
        except Exception as e:
            print(f"  ⚠️  Error en log: {e}")
    
    async def run(self):
        """Main loop to check flights periodically"""
        print("🚀 Flight Tracker Iniciado!")
        print(f"📧 Alertas por email: {self.config['email_to']}")
        print(f"⏰ Intervalo de búsqueda: cada {self.config['check_interval_hours']} horas")
        print(f"💱 Tasa de conversión: 1 USD = {self.ars_to_usd_rate} ARS (aproximado)")
        print(f"📋 Monitoreando {len(self.config['routes'])} rutas:")
        for route in self.config['routes']:
            print(f"   • {route['name']} ({route['date']}) - máx ${route['max_price']} USD")
        
        while True:
            try:
                await self.check_all_routes()
                
                # Wait for next check
                next_check = datetime.now() + timedelta(hours=self.config['check_interval_hours'])
                print(f"\n💤 Durmiendo hasta {next_check.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"{'='*70}\n")
                
                await asyncio.sleep(self.config['check_interval_hours'] * 3600)
                
            except KeyboardInterrupt:
                print("\n\n👋 Flight Tracker detenido por el usuario")
                break
            except Exception as e:
                print(f"\n❌ Error en el bucle principal: {e}")
                print("Reintentando en 10 minutos...")
                await asyncio.sleep(600)

async def main():
    tracker = FlightTracker()
    await tracker.run()

if __name__ == "__main__":
    asyncio.run(main())

# ✈️ Flight Price Tracker (Google Flights Edition)

**NO API SIGNUP NEEDED!** This version scrapes Google Flights directly - just need a Gmail app password and you're ready to go.

---

## 📋 Your Flight Configuration

**Route 1: Tucumán → Buenos Aires**
- Date: May 1st, 2026
- Airports: TUC → AEP or EZE
- Max Price: $50 USD
- Direct flights only, departing before 12:00 PM

**Route 2: Buenos Aires → Rio de Janeiro**
- Date: May 2nd, 2026
- Airports: AEP/EZE → GIG
- Max Price: $250 USD
- Direct flights only, departing before 12:00 PM

**Excluded Airlines:** Flybondi

**Email Alerts:** calvoledesma91@gmail.com

**Check Frequency:** Every 6 hours

---

## 🚀 SUPER SIMPLE SETUP (5 minutes!)

### Step 1: Get Gmail App Password (2 minutes)

1. Go to https://myaccount.google.com/security
2. Make sure **2-Step Verification** is enabled
3. Search for "App passwords" (or go to https://myaccount.google.com/apppasswords)
4. Create new app password:
   - App: Mail
   - Device: Other (name it "Flight Tracker")
5. **Copy the 16-character password** (no spaces)

That's it! No other signups needed! ✅

---

## 💻 Deploy to Railway (FREE - Recommended)

### Quick Deploy (3 minutes):

1. **Create GitHub Repo**
   - Upload all these files to a new GitHub repository
   - Or fork/clone this repo

2. **Go to Railway**
   - Visit https://railway.app
   - Sign up with GitHub (free)
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your flight-tracker repo

3. **Add Environment Variable**
   - In Railway dashboard, go to "Variables"
   - Add ONE variable:
     ```
     EMAIL_PASSWORD = your_16_char_gmail_app_password
     ```
   - Click "Deploy"

4. **Done!** 🎉
   - Check "Logs" to see it running
   - First check happens immediately
   - You'll get an email if flights are found

---

## 🎯 What Happens Next

1. ✅ **Immediate first check** after deployment
2. 🔍 **Checks Google Flights every 6 hours** (4 times/day)
3. 📧 **Sends email** when flights below your price are found
4. 📊 **Logs all findings** to alerts_log.json
5. ♾️ **Runs 24/7 automatically**

---

## 📧 Email Alerts Look Like This

**Subject:** ✈️ Flight Alert: Tucumán to Buenos Aires - Prices from $45.00

**Body includes:**
- ✅ Your target price vs actual price
- 🛫 Departure and arrival times  
- ✈️ Airline information
- ⏱️ Flight duration
- 🔗 Direct link to book on Google Flights

---

## ⚙️ Customization

### Change Check Frequency

Edit `config.json`:
```json
"check_interval_hours": 4  // Check every 4 hours instead of 6
```

**How often should you check?**
- Every 4 hours = 6 checks/day (more alerts, uses more resources)
- Every 6 hours = 4 checks/day (recommended balance)
- Every 12 hours = 2 checks/day (light usage)

### Adjust Target Prices

Edit `config.json`:
```json
{
  "name": "Tucumán to Buenos Aires",
  "max_price": 60  // Changed from 50 to 60
}
```

### Change Time Filter

Current: Only flights departing **before 12:00 PM**

To allow afternoon flights, edit the code in `flight_tracker.py`:
```python
# Find this section and comment it out:
# if departure_hour >= 12:
#     continue
```

### Add More Excluded Airlines

Edit `config.json`:
```json
"excluded_airlines": ["FO", "WJ", "AR"]  // Exclude Flybondi, JetSmart, Aerolíneas
```

Airline codes:
- `FO` = Flybondi
- `WJ` = JetSmart  
- `AR` = Aerolíneas Argentinas
- `LA` = LATAM
- `G3` = GOL

---

## 🐛 Troubleshooting

### "No flights found"
- **Flights for May 2026 might not be released yet**
  - Airlines typically release flights 6-11 months in advance
  - Try testing with a closer date (July/August 2026) first
- Google Flights might be blocking the scraper
  - The tracker will retry on next check
  - This is normal and usually resolves itself

### "Error sending email"
- Double-check your Gmail app password (16 characters, no spaces)
- Verify 2-Step Verification is enabled on your Gmail
- Make sure you're using calvoledesma91@gmail.com

### "Scraping failed" or timeout errors
- This is normal! Google Flights can be tricky to scrape
- The tracker will automatically retry on next check
- If it happens repeatedly, Google might be rate-limiting
  - Solution: Increase `check_interval_hours` to 12 or 24

### Railway deployment fails
- Make sure Dockerfile is in your repo
- Check that all files uploaded correctly
- Look at Railway logs for specific error

---

## 📊 Monitoring Your Tracker

### Check if it's running:

**Railway:**
1. Go to your project
2. Click "Deployments" 
3. Click "View Logs"

You should see:
```
🚀 Flight Tracker Started!
📧 Email alerts: calvoledesma91@gmail.com
⏰ Check interval: every 6 hours
```

### View alert history:

The tracker creates `alerts_log.json` with all price drops found:
```json
{
  "timestamp": "2026-04-10T10:30:00",
  "route": "Tucumán to Buenos Aires",
  "flights_found": 3,
  "min_price": 45.50,
  "max_price": 49.99
}
```

---

## 💰 Costs

**100% FREE!**
- No API signups needed ✅
- No API keys required ✅  
- Railway free tier: $5/month credit
- This tracker uses: ~$1-2/month (well within free tier)

---

## 🔒 Privacy & Security

- ✅ Your Gmail app password is stored securely in Railway
- ✅ Never commits secrets to GitHub (uses `.gitignore`)
- ✅ Only you receive the email alerts
- ✅ No data shared with third parties
- ✅ All code is open source and transparent

---

## ⚡ Advanced: Local Testing

Want to test before deploying?

1. **Install Python 3.11+**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```
3. **Create `.env` file:**
   ```
   EMAIL_PASSWORD=your_gmail_app_password
   ```
4. **Run:**
   ```bash
   python flight_tracker.py
   ```

---

## 💡 Pro Tips

1. **First email might go to spam**
   - Check spam folder after first deployment
   - Mark as "Not Spam"
   - Future alerts will go to inbox

2. **Test with closer dates first**
   - If May 2026 shows no results, try testing with July 2026
   - This confirms the tracker is working
   - Then switch back to your actual dates

3. **Be ready to book fast**
   - When you get an alert, prices can change within hours
   - Have your payment method ready
   - Book directly with the airline or use Google Flights link

4. **Monitor logs weekly**
   - Especially in first month
   - Make sure scraping is working
   - Adjust check frequency if needed

5. **Update dates as they get closer**
   - Edit `config.json` in your GitHub repo
   - Railway will auto-deploy changes
   - More data available as departure date approaches

---

## 🔄 How Google Flights Scraping Works

This tracker:
1. Opens Google Flights in a headless browser (Playwright)
2. Searches for your specific route and date
3. Extracts price, airline, time, and flight data
4. Filters based on your criteria
5. Sends email if good deals found

**Important:**
- Scraping can be less reliable than APIs
- Google might occasionally block requests
- Tracker automatically retries if this happens
- This is normal and expected behavior

---

## 📞 Need Help?

**Common issues:**
1. Flights not found → Dates might be too far out, try closer dates to test
2. Email not received → Check spam, verify app password
3. Scraping errors → Normal! Will retry on next check
4. Deployment fails → Check all files uploaded to GitHub

---

## 🎯 What Makes This Different

✅ **No API signups** - Just Gmail app password
✅ **No API keys** - No Amadeus, Skyscanner, etc.
✅ **Free forever** - No paid API tiers
✅ **Real Google Flights data** - Same prices you'd see manually
✅ **Simple setup** - 5 minutes total

---

**Ready to catch cheap flights? Let's go! 🚀**

*Check QUICKSTART.md for step-by-step deployment guide*
# flight-tracker

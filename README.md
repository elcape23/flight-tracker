# ✈️ Flight Price Tracker - ARS Version (Updated!)

## 🆕 What's New in This Version

✅ **Handles ARS (Argentine Peso) pricing** - Automatically converts to USD
✅ **Better scraping for Argentine routes** - Optimized for local flights
✅ **Improved currency detection** - Works with both ARS and USD
✅ **More robust text extraction** - Fallback methods if standard scraping fails
✅ **Spanish language support** - Email alerts in Spanish

---

## 🔧 Key Fix

**Problem:** Tracker was looking for USD prices, but Google Flights shows ARS for Argentine routes

**Solution:** 
- Now detects ARS prices (e.g., "$ 40.000" or "ARS 40,000")
- Automatically converts to USD using approximate rate: **1,000 ARS = 1 USD**
- Compares converted price against your USD target

**Example:**
- You see: **ARS 40,000** on Google Flights for TUC → BUE
- Tracker converts: **40,000 ÷ 1,000 = $40 USD**
- Your target: **$50 USD**
- ✅ **Match! Email alert sent!**

---

## 💱 Currency Conversion

The tracker uses: **1 USD = 1,000 ARS** (approximate)

**To update the exchange rate:**
1. Edit `config.json`
2. Change `"ars_to_usd_rate": 1000` to current rate
3. Commit to GitHub
4. Railway auto-deploys

**Current rate (as of April 2026):**
- Official: ~900-1100 ARS per USD
- Blue/Parallel: May vary

---

## 🚀 How to Update Your Running Tracker

### Option 1: Update Files in GitHub (Recommended)

1. **Go to your GitHub repo**
2. **Delete old `flight_tracker.py`**
3. **Upload new `flight_tracker.py`** from this zip
4. **Replace `config.json`** with new version
5. **Railway will auto-redeploy** ✅

### Option 2: Fresh Deploy

1. Delete current Railway service
2. Delete/create new GitHub repo
3. Upload all files from this zip
4. Deploy to Railway
5. Add EMAIL_PASSWORD variable

---

## 🎯 What to Expect Now

With the updated tracker:

✅ **Should find JetSmart flights at ARS 40,000**
- Converts to ~$40 USD
- Below your $50 target
- ✅ Email alert sent!

✅ **Better error handling**
- Multiple scraping methods
- Fallback text extraction
- More reliable results

✅ **Spanish email alerts**
- Subject: "¡Vuelo Barato! TUC → BUE - Desde $40 USD (ARS 40.000)"
- Body in Spanish
- Shows both USD and ARS prices

---

## 📧 Email Alert Example

When flights are found, you'll receive:

**Subject:** ✈️ ¡Vuelo Barato! Tucumán to Buenos Aires - Desde $40 USD (ARS 40.000)

**Body shows:**
- 🎯 Your target: $50 USD
- 💰 Best price found: $40 USD (ARS 40,000)
- ✈️ Airline: JetSmart
- 🕐 Departure/Arrival times
- 🔗 Direct link to Google Flights

---

## 🐛 Troubleshooting

### "Still no flights found"

Check the logs for:
```
✓ Found X results using selector: ...
✓ Extracted Y flights from TUC-AEP
```

If you see these, scraper is working!

### "Prices don't match"

The tracker shows USD equivalent. If you see:
- Google Flights: ARS 40,000
- Email alert: $40 USD
- ✅ This is correct (40,000 ÷ 1,000 = 40)

### "Exchange rate is wrong"

Update in `config.json`:
```json
"ars_to_usd_rate": 1100  // Change to current rate
```

---

## 📊 Your Settings

**Route 1:** TUC → AEP/EZE (May 1, 2026)
- Max: $50 USD (≈ ARS 50,000)
- Direct flights only
- Before 12:00 PM
- Excludes: Flybondi

**Route 2:** BUE → GIG (May 2, 2026)
- Max: $250 USD (≈ ARS 250,000)
- Direct flights only  
- Before 12:00 PM
- Excludes: Flybondi

**Note:** JetSmart (WJ) is **NOT** excluded, so you'll get alerts for JetSmart flights!

---

## ⚙️ Optional: Exclude JetSmart Too

If you also want to exclude JetSmart:

Edit `config.json`:
```json
"excluded_airlines": ["FO", "WJ"]
```

Airline codes:
- `FO` = Flybondi
- `WJ` = JetSmart
- `AR` = Aerolíneas Argentinas
- `LA` = LATAM

---

## 🎉 Expected Results

After updating:

**Within next 6 hours**, you should get an email alert for:
- ✈️ JetSmart TUC → BUE at ~ARS 40,000 ($40 USD)
- ✅ Below your $50 target
- ✅ Direct flight
- ✅ Morning departure (if before noon)

---

**Update your GitHub repo with these files and watch the magic happen!** 🚀

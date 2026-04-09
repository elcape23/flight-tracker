# 🔧 Troubleshooting Guide

## Common Issues & Solutions

### 1️⃣ "I can't find App Passwords in my Google Account"

**Problem:** App Passwords option is missing

**Solution:**
1. First enable 2-Step Verification:
   - Go to https://myaccount.google.com/security
   - Find "2-Step Verification"
   - Click "Get Started" and follow steps
2. Once 2-Step is enabled, go back to:
   - https://myaccount.google.com/apppasswords
3. Now you should see the option to create app passwords

**Still not working?**
- Make sure you're signed in with calvoledesma91@gmail.com
- Some Google Workspace accounts disable this feature
- Try using a personal Gmail account instead

---

### 2️⃣ "Deployment failed on Railway"

**Check these:**

**Missing Dockerfile?**
- Make sure `Dockerfile` is in your GitHub repo root
- It should be named exactly `Dockerfile` (no extension)

**Wrong Python version?**
- Check Dockerfile uses Python 3.11
- Railway logs will show the exact error

**Environment variable not set?**
- Go to Railway → Variables
- Make sure EMAIL_PASSWORD exists
- Value should be 16 characters, no spaces

**How to fix:**
1. Check Railway logs for exact error
2. Fix the issue in GitHub
3. Railway will auto-redeploy

---

### 3️⃣ "No flights found" in logs

**This is usually NORMAL!** Here's why:

**Flights for May 2026 might not be available yet:**
- Airlines typically release flights 6-11 months in advance
- As of April 2026, May flights should be available
- But pricing might not be finalized yet

**How to test if tracker is working:**
1. Edit `config.json` on GitHub
2. Change dates to a closer month (June or July 2026)
3. Commit changes
4. Wait for next check
5. If flights found → tracker works! Change dates back to May

**Google Flights might not have data:**
- Some routes have limited data
- Try searching manually on Google Flights first
- If Google shows flights, tracker will find them eventually

---

### 4️⃣ "Error sending email" in logs

**Possible causes:**

**Wrong Gmail App Password:**
```
ERROR: Authentication failed
```
**Fix:**
- Regenerate app password: https://myaccount.google.com/apppasswords
- Copy it carefully (16 characters, no spaces)
- Update EMAIL_PASSWORD in Railway

**2-Step Verification not enabled:**
```
ERROR: Less secure app access
```
**Fix:**
- Enable 2-Step Verification
- Then create new app password

**Gmail blocking the login:**
```
ERROR: Too many login attempts
```
**Fix:**
- Wait 30 minutes
- Try again
- Consider increasing check_interval_hours to reduce frequency

---

### 5️⃣ "Scraping failed" or "Timeout" errors

**This is NORMAL!** Web scraping can be unreliable.

**Why this happens:**
- Google Flights changes their HTML structure
- Temporary network issues
- Google rate-limiting
- Page loaded too slowly

**What the tracker does:**
- Automatically retries on next check
- Logs the error but continues running
- Usually resolves itself

**When to worry:**
- If it fails **every single time** for 24+ hours
- Then Google might be actively blocking

**How to fix persistent scraping issues:**
1. Increase check interval:
   ```json
   "check_interval_hours": 12
   ```
2. This reduces request frequency
3. Google is less likely to block
4. You still get 2 checks per day

---

### 6️⃣ "Build takes forever" on Railway

**Normal build time:** 3-5 minutes

**Why it's slow:**
- Playwright needs to download Chromium browser (~200MB)
- First build is always slowest
- Subsequent builds use cache (faster)

**If stuck for 10+ minutes:**
- Click "Cancel Build"
- Click "Restart Deployment"
- Usually works on second try

---

### 7️⃣ "No email received after alert in logs"

**Check these in order:**

1. **Spam/Junk folder**
   - First email often goes to spam
   - Mark as "Not Spam"

2. **Correct email in config?**
   - Open `config.json`
   - Verify: `"email_to": "calvoledesma91@gmail.com"`

3. **Email password correct?**
   - Railway → Variables → EMAIL_PASSWORD
   - Should be exactly 16 characters
   - No spaces, no quotes

4. **Gmail blocking?**
   - Go to https://myaccount.google.com/notifications
   - Check for security alerts
   - Approve the login if needed

---

### 8️⃣ "Tracker stopped working after few days"

**Possible causes:**

**Railway free tier limit:**
- Free tier gives $5/month
- This tracker uses ~$1-2/month
- Should not hit limits

**Build failed:**
- Check Railway → Deployments
- Look for failed builds
- Redeploy if needed

**Environment variable deleted:**
- Go to Railway → Variables
- Make sure EMAIL_PASSWORD still exists
- Re-add if missing

**How to restart:**
- Railway → Click your service
- Click "Restart"
- Check logs to confirm it's running

---

### 9️⃣ "Prices in email don't match Google Flights"

**This can happen because:**

**Prices change quickly:**
- Flight prices update every few minutes
- By the time you click the link, price changed
- This is normal - book fast!

**Currency conversion:**
- Tracker shows USD
- Google might show ARS
- Exchange rates fluctuate

**Different search parameters:**
- Tracker searches specific dates
- Manual search might show different options
- Always verify before booking

---

### 🔟 "Want to change my flight dates/prices"

**Easy! Just edit config.json:**

1. Go to your GitHub repository
2. Click `config.json`
3. Click the pencil icon (Edit)
4. Make your changes:
   ```json
   {
     "date": "2026-06-15",  // Changed date
     "max_price": 75        // Changed price
   }
   ```
5. Scroll down, click "Commit changes"
6. Railway automatically deploys the update
7. Check logs to confirm new settings

---

## 🆘 Still Having Issues?

### Step 1: Check the Logs
Railway → Deployments → View Logs

Look for:
- ✅ `🚀 Flight Tracker Started!` = Running
- ✅ `🔍 Flight Check Started` = Checking flights
- ⚠️ Error messages = Something wrong

### Step 2: Common Error Messages

**"ModuleNotFoundError"**
- Missing dependency
- Check requirements.txt uploaded correctly
- Redeploy

**"Permission denied"**
- Wrong file permissions
- Usually fixes itself on restart

**"Connection refused"**
- Network issue
- Will retry automatically

**"Rate limit exceeded"**
- Too many requests to Google
- Increase check_interval_hours

### Step 3: Full Reset

If nothing works, try fresh start:

1. Delete Railway service
2. Create new Railway project
3. Deploy from GitHub again
4. Add EMAIL_PASSWORD variable
5. Check logs

---

## 📊 How to Know It's Working

**Good signs in logs:**
```
🚀 Flight Tracker Started!
📧 Email alerts: calvoledesma91@gmail.com
⏰ Check interval: every 6 hours
🔍 Flight Check Started: 2026-04-10 10:30:00
📍 Checking: Tucumán to Buenos Aires
  🔍 Searching Google Flights...
  ✓ Found 15 flight options
  📊 Found 15 total flights
  ✓ 3 match your criteria
  ✅ Email sent! 3 flights found
```

**Bad signs:**
```
❌ Error: Unable to connect
❌ Error sending email
❌ Error: Timeout
(repeated constantly)
```

---

## 💡 Pro Tips

1. **Test with closer dates first**
   - Use July 2026 to verify tracker works
   - Then switch back to May 2026

2. **Check logs weekly**
   - Make sure it's still running
   - Look for patterns in errors

3. **Keep EMAIL_PASSWORD secure**
   - Don't share it
   - Don't commit to GitHub
   - It's stored safely in Railway

4. **Bookmark Railway dashboard**
   - Easy access to logs
   - Monitor deployment status

5. **First alert might take days**
   - Be patient
   - Prices need to drop below target
   - When it happens, you'll know!

---

**Still stuck? Check the full README.md for more info!**

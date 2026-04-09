# 🚀 QUICKSTART - Deploy in 5 Minutes

## ✅ What You Need

1. Gmail account (you already have: calvoledesma91@gmail.com) ✅
2. GitHub account (free - create at https://github.com)
3. Railway account (free - create at https://railway.app)

**That's it! No API signups! No complicated setup!**

---

## 📝 Step-by-Step

### STEP 1: Get Gmail App Password (2 min)

1. Go to: https://myaccount.google.com/apppasswords
2. Sign in with calvoledesma91@gmail.com
3. If you don't see "App passwords":
   - Go to: https://myaccount.google.com/security
   - Enable "2-Step Verification" first
   - Then go back to App passwords
4. Create app password:
   - Choose app: **Mail**
   - Choose device: **Other** (type "Flight Tracker")
5. Click **Generate**
6. **COPY the 16-character password** (looks like: `abcd efgh ijkl mnop`)
   - Remove spaces when you paste it later
   - It should be exactly 16 characters

✅ **You now have:** `abcdefghijklmnop` (example)

---

### STEP 2: Upload to GitHub (1 min)

1. Go to https://github.com/new
2. Create new repository:
   - Name: `flight-tracker`
   - Public or Private (your choice)
   - Click "Create repository"
3. Upload files:
   - Click "uploading an existing file"
   - Drag ALL files from the flight-tracker folder
   - Click "Commit changes"

✅ **Your code is now on GitHub!**

---

### STEP 3: Deploy to Railway (2 min)

1. Go to https://railway.app
2. Click **"Login"** → Sign up with GitHub
3. Click **"New Project"**
4. Click **"Deploy from GitHub repo"**
5. Select your `flight-tracker` repository
6. Wait for deployment to start...

---

### STEP 4: Add Your Email Password (30 sec)

1. In Railway, click on your deployed service
2. Go to **"Variables"** tab
3. Click **"New Variable"**
4. Add this:
   ```
   Key: EMAIL_PASSWORD
   Value: [paste your 16-char Gmail app password]
   ```
5. Click **"Add"**

Railway will automatically restart your tracker!

---

### STEP 5: Verify It's Working (30 sec)

1. In Railway, click **"Deployments"** tab
2. Click **"View Logs"**
3. You should see:
   ```
   🚀 Flight Tracker Started!
   📧 Email alerts: calvoledesma91@gmail.com
   ⏰ Check interval: every 6 hours
   📋 Monitoring 2 routes
   ```

4. Wait 2-5 minutes, you should see:
   ```
   🔍 Flight Check Started: 2026-04-10 10:30:00
   📍 Checking: Tucumán to Buenos Aires
   ```

---

## 🎉 YOU'RE DONE!

Your tracker is now:
- ✅ Running 24/7 in the cloud
- ✅ Checking flights every 6 hours  
- ✅ Sending alerts to calvoledesma91@gmail.com

---

## 📧 What to Expect

**First check:** Within 5 minutes of deployment

**If flights are found below your price:**
- 📧 You'll get an email with flight details
- 🔗 Direct link to book on Google Flights

**If no flights found:**
- That's normal! May 2026 flights might not be available yet
- Airlines typically release flights 6-11 months ahead
- The tracker will keep checking every 6 hours
- You'll get alerted as soon as prices drop

**First email might go to spam:**
- Check your spam folder
- Mark as "Not Spam"
- Future alerts will go to inbox

---

## 🐛 Quick Troubleshooting

**"No logs showing"**
- Wait 2-3 minutes after adding EMAIL_PASSWORD
- Click "Restart" in Railway

**"Build failed"**  
- Make sure all files uploaded to GitHub
- Check Dockerfile is in root folder

**"No email received"**
- Check spam folder first
- Verify EMAIL_PASSWORD has no spaces (exactly 16 chars)
- Make sure 2-Step Verification is enabled

**"Scraping errors in logs"**
- This is NORMAL! Google Flights can be tricky
- Tracker will retry automatically
- Don't worry unless it fails every single time

---

## ⚙️ Change Settings Later

**To modify your tracker:**
1. Edit `config.json` in your GitHub repo
2. Commit changes
3. Railway automatically deploys new version

**Examples:**
- Change check frequency: `"check_interval_hours": 4`
- Adjust prices: `"max_price": 60`
- Add excluded airlines: `"excluded_airlines": ["FO", "WJ"]`

---

## 💰 Cost

**$0.00 - Completely FREE!**

Railway gives you $5/month credit
This tracker uses ~$1-2/month
= Free forever! 🎉

---

## 📱 Next Steps

1. ✅ Check spam folder in 5 minutes
2. ✅ Mark first email as "Not Spam"  
3. ✅ Bookmark your Railway dashboard
4. ✅ Check logs weekly to ensure it's running
5. ✅ Be ready to book when you get an alert!

---

**That's it! Happy flight hunting! ✈️**

*Having issues? Check README.md for detailed troubleshooting*

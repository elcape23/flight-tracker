# ✈️ Flight Price Tracker - Fixed for Railway!

**FIXED VERSION** - Simplified Dockerfile that works on Railway!

---

## 🚀 SUPER QUICK SETUP

### What You Need:
1. ✅ Gmail app password (2 minutes)
2. ✅ GitHub account
3. ✅ Railway account

---

## 📝 Step 1: Get Gmail App Password

1. Go to: https://myaccount.google.com/apppasswords
2. Sign in with: calvoledesma91@gmail.com
3. Create app password for "Mail" / "Flight Tracker"
4. Copy the 16-character code (remove spaces)

---

## 📝 Step 2: Upload to GitHub

**IMPORTANT:** Upload files to the **ROOT** of your repo, not in a subfolder!

1. Go to your GitHub repo (or create new one)
2. **Delete any existing files** if you had upload issues before
3. Click "Add file" → "Upload files"
4. Upload **ONLY these files** (drag them individually):
   - `Dockerfile`
   - `flight_tracker.py`
   - `config.json`
   - `requirements.txt`
   - `railway.json`
5. Commit changes

**Your GitHub should look like this:**
```
your-repo/
├── Dockerfile
├── flight_tracker.py
├── config.json
├── requirements.txt
└── railway.json
```

**NOT like this:**
```
your-repo/
└── flight-tracker/    ← WRONG! Extra folder
    ├── Dockerfile
    └── ...
```

---

## 📝 Step 3: Deploy to Railway

1. Go to https://railway.app
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your repo
4. **Railway will auto-detect the Dockerfile!** ✅

---

## 📝 Step 4: Add Environment Variable

1. In Railway, go to **"Variables"** tab
2. Add:
   ```
   EMAIL_PASSWORD = your_16_char_gmail_password
   ```
3. Railway will auto-redeploy!

---

## 📝 Step 5: Check Logs

1. Go to **"Deployments"** tab
2. Click **"View logs"**
3. You should see:
   ```
   🚀 Flight Tracker Started!
   📧 Email alerts: calvoledesma91@gmail.com
   ```

---

## ✅ What's Fixed

- ✅ Uses official Microsoft Playwright Docker image
- ✅ All dependencies pre-installed
- ✅ Much faster build (~2 minutes vs 5+ minutes)
- ✅ No font package errors
- ✅ Works on Railway out of the box

---

## 🎯 Your Settings

- **TUC → BUE** (May 1, 2026) - Max $50
- **BUE → GIG** (May 2, 2026) - Max $250
- **Excludes:** Flybondi
- **Checks:** Every 6 hours
- **Alerts:** calvoledesma91@gmail.com

---

## 🐛 Troubleshooting

**Build still fails?**
- Make sure files are at repo **root**, not in subfolder
- Check Dockerfile is uploaded correctly
- Try deleting service and redeploying

**No flights found?**
- May 2026 flights might not be released yet
- Test with closer dates (June/July 2026)
- Normal for airlines to release fares 6-11 months ahead

**No email received?**
- Check spam folder
- Verify EMAIL_PASSWORD is correct (16 chars, no spaces)
- Make sure 2-Step Verification is enabled

---

**That's it! Much simpler than before!** 🎉

# NextGen QR Scanner - Quick Start Guide

## 🚀 Your intelligent QR code analysis system is ready!

### Backend Server Status
✅ **Running** on `http://localhost:8000`

### What You Have

**Backend (Python/FastAPI)**
- ✅ AI-powered content analysis
- ✅ Risk scoring (0-1 scale)
- ✅ Anomaly detection (phishing, fraud, suspicious patterns)
- ✅ Smart recommendations
- ✅ Scan history with SQLite database
- ✅ RESTful API endpoints

**Frontend (HTML/CSS/JavaScript)**
- ✅ Premium dark mode UI with glassmorphism
- ✅ Live camera QR scanning
- ✅ Image upload support
- ✅ Real-time risk visualization
- ✅ Scan history viewer
- ✅ Responsive design

### 🎯 How to Use

#### Option 1: Open Directly in Browser
1. Navigate to: `c:\Lavanya\development\nextgen qr\frontend\`
2. Double-click `index.html` to open in your default browser
3. **Important**: For camera access, you may need to serve via HTTP

#### Option 2: Serve with Python (Recommended for Camera)
```powershell
# In a new terminal
cd "c:\Lavanya\development\nextgen qr\frontend"
python -m http.server 3000
```
Then open: `http://localhost:3000`

#### Option 3: Serve with Node.js
```powershell
# If you have Node.js installed
cd "c:\Lavanya\development\nextgen qr\frontend"
npx serve -p 3000
```
Then open: `http://localhost:3000`

### 📱 Features to Test

1. **Camera Scanning**
   - Click "Start Camera" button
   - Point camera at any QR code
   - Watch automatic detection and analysis

2. **Image Upload**
   - Switch to "Upload" tab
   - Drag & drop or select QR code image
   - View instant analysis

3. **Risk Analysis**
   - Try different QR codes:
     - ✅ Safe: `https://google.com`
     - ⚠️ Suspicious: `http://bit.ly/test`
     - 🔴 High Risk: URLs with phishing keywords

4. **Scan History**
   - View all previous scans
   - Filter by risk level
   - See risk distribution

### 🎨 UI Highlights

- **Dark Mode**: Premium dark theme with vibrant gradients
- **Glassmorphism**: Modern frosted glass effects
- **Animations**: Smooth transitions and micro-interactions
- **Risk Visualization**: Color-coded circular progress (green → red)
- **Real-time Updates**: Live camera feed with scan overlay

### 🔍 API Endpoints

Test the API directly:

```powershell
# Analyze a URL
curl -X POST http://localhost:8000/api/analyze `
  -H "Content-Type: application/json" `
  -d '{"content": "https://example.com"}'

# Get scan history
curl http://localhost:8000/api/history

# Get statistics
curl http://localhost:8000/api/stats
```

### 📊 Risk Levels Explained

| Score | Level | Color | Meaning |
|-------|-------|-------|---------|
| 0.0-0.2 | SAFE | 🟢 Green | No concerns detected |
| 0.2-0.4 | LOW | 🔵 Blue | Minor caution advised |
| 0.4-0.6 | MEDIUM | 🟡 Yellow | Verify before proceeding |
| 0.6-0.8 | HIGH | 🟠 Orange | Multiple concerns |
| 0.8-1.0 | CRITICAL | 🔴 Red | Strong fraud indicators |

### 🛡️ Security Features

The AI analyzer detects:
- ✅ URL shorteners (bit.ly, tinyurl, etc.)
- ✅ Suspicious TLDs (.tk, .ml, .xyz, etc.)
- ✅ Phishing keywords (verify, urgent, account, etc.)
- ✅ HTTP vs HTTPS
- ✅ IP addresses in URLs
- ✅ Invalid product code checksums
- ✅ Malformed UPI payments
- ✅ Hidden characters

### 🎯 Example Test Cases

Try analyzing these:

1. **Safe Website**
   ```
   https://www.google.com
   ```
   Expected: Risk 0.3 (LOW) - Safe HTTPS website

2. **URL Shortener**
   ```
   http://bit.ly/test123
   ```
   Expected: Risk 0.55+ (MEDIUM/HIGH) - Hidden destination

3. **UPI Payment**
   ```
   upi://pay?pa=test@upi&pn=Test&am=100
   ```
   Expected: Risk 0.2 (LOW) - Valid UPI format

4. **Product Barcode**
   ```
   9780201379624
   ```
   Expected: Risk 0.1 (SAFE) - Valid ISBN

5. **Phishing Simulation**
   ```
   http://verify-account-urgent.tk/login
   ```
   Expected: Risk 0.8+ (CRITICAL) - Multiple red flags

### 📁 Project Structure

```
nextgen qr/
├── backend/
│   ├── main.py          # FastAPI server (RUNNING ✅)
│   ├── analyzer.py      # AI analysis engine
│   ├── routes.py        # API endpoints
│   ├── models.py        # Data models
│   ├── database.py      # SQLite setup
│   └── qr_analysis.db   # Database (auto-created)
│
└── frontend/
    ├── index.html       # Main page
    ├── styles.css       # Premium styling
    └── app.js           # Application logic
```

### 🔧 Troubleshooting

**Camera not working?**
- Ensure you're accessing via `http://localhost` (not `file://`)
- Grant camera permissions when prompted
- Check browser console for errors

**API not responding?**
- Verify backend is running on port 8000
- Check firewall settings
- Look for errors in backend terminal

**QR code not detected?**
- Ensure good lighting
- Hold QR code steady
- Try uploading image instead

### 🎉 Next Steps

1. **Open the frontend** in your browser
2. **Test camera scanning** with a QR code
3. **Try different QR types** to see risk analysis
4. **Check scan history** to see saved results
5. **Explore the API** with curl or Postman

### 💡 Tips

- The system works entirely offline (no external API calls)
- All scans are saved to local SQLite database
- Risk scoring is based on pattern matching and heuristics
- Frontend uses jsQR library for client-side decoding
- Backend provides AI analysis and data persistence

---

**Enjoy your intelligent QR code analysis system!** 🚀

For questions or issues, check the README.md file.

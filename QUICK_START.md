# 🚀 QUICK START GUIDE

## What's New ✨

Your Resume Job Predictor now finds **REAL job listings** with direct links! Here's what's included:

### ✅ Complete Features
1. **Interactive React Frontend** - Beautiful, responsive UI with smooth animations
2. **3 Main Pages:**
   - 🏠 **Home Page** - About the app with features and how to use
   - 📤 **Find Jobs Page** - Upload resume with drag-and-drop
   - 🎯 **Results Page** - View real job listings matching your profile

3. **Real Job Cards** - Each job shows:
   - **Job Title** - Exact position title
   - **Company Name** - Hiring company
   - **Location** - Job location (mostly Remote)
   - **Posted Date** - How long ago (filters for last 3 days!)
   - **Job Description** - What the role involves
   - **Salary Range** - Estimated compensation
   - **Job Source** - From We Work Remotely, RemoteOK, Stack Overflow, GitHub, etc
   - **🔗 View Job Posting** - Direct link to apply!

4. **Smart Job Matching** - Uses Grok AI to:
   - Analyze your resume
   - Extract skills and experience
   - Search for REAL jobs matching your profile
   - Filter jobs posted in the last 3 days only
   - Provide direct application links

---

## Installation & Running 🎯

### Option 1: Windows Users (Easiest!)
```bash
# Double-click run.bat
# Or open Command Prompt and type:
run.bat
```

### Option 2: Linux/Mac Users
```bash
chmod +x run.sh
./run.sh
```

### Option 3: Manual Installation
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the app
python app.py

# 3. Open browser to http://localhost:5000
```

---

## Using the App 👨‍💼

### Step 1: Home Page
- Learn about the app features
- Click "🔍 Find Jobs Now" to start

### Step 2: Upload Resume
- Drag and drop your resume file OR
- Click to browse and select file
- Supported: PDF, TXT, DOC, DOCX

### Step 3: Get Real Job Results
- Wait for AI to analyze (usually 10-30 seconds)
- See real job openings from multiple sources
- All jobs posted in the last 3 days

### Step 4: Apply to Jobs
- View company name, location, salary
- Read job description
- Click "🔗 View Job Posting" to apply directly
- Open job link in new tab

### Step 5: Navigate
- Use "← Back to Upload" to search again
- Use navigation bar to go to Home
- Try with different resumes

---

## Key Features 🌟

### ✅ Real Jobs with Links
- Get actual job listings from job boards
- Each job has a direct application link
- No fake or sample jobs

### ✅ Recent Postings Only
- Only shows jobs posted in last 3 days
- No outdated job listings
- Fresh opportunities

### ✅ Matched to Your Skills
- AI analyzes your resume
- Extracts your skills and experience
- Finds relevant positions
- Shows jobs you're likely qualified for

### ✅ Multiple Sources
- We Work Remotely
- RemoteOK
- Stack Overflow Jobs
- GitHub Jobs
- And more!

---

## File Structure 📁

```
resume_job_predict/
├── app.py                 ← Flask backend (Grok API integration)
├── requirements.txt       ← Python dependencies
├── package.json          ← Node dependencies (info only)
├── README.md             ← Full documentation
├── QUICK_START.md        ← This file!
├── setup.py              ← Auto-setup script
├── run.bat               ← Windows launcher
├── run.sh                ← Linux/Mac launcher
├── .gitignore            ← Git ignore rules
├── templates/
│   └── index.html        ← React app (embedded in single file)
├── uploads/              ← Stores uploaded resumes
└── static/
    └── app.js            ← Standalone React components
```

---

## Grok API Configuration ⚙️

The app uses this Grok API key:
```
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
```

To use your own key, edit `app.py`:
```python
GROK_API_KEY = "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"
```

---

## Troubleshooting 🔧

### "Port 5000 already in use"
```bash
# Change port in app.py (last line):
app.run(debug=True, host='0.0.0.0', port=8000)  # Use 8000 instead
```

### "pdfplumber not found"
```bash
pip install pdfplumber --upgrade
```

### "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### App not responding
- Make sure you're on `http://localhost:5000`
- Check terminal for error messages
- Restart the app

---

## Technology Stack 💻

### Backend
- **Flask** - Web server
- **Grok API** - AI analysis
- **PDFPlumber** - PDF reading

### Frontend  
- **React 18** - UI framework
- **CSS3** - Beautiful animations
- **Vanilla JS** - No build tools needed!

---

## Key Features 🌟

### AI-Powered Recommendations
- Analyzes your resume using Grok API
- Suggests 5 most relevant positions
- Provides salary estimates

### Beautiful Interactive UI
- Gradient purple background
- Smooth page transitions
- Hover effects on cards
- Responsive design (mobile-friendly)

### Easy File Upload
- Drag-and-drop support
- Multiple file formats
- Real-time file name display

### Developer-Friendly
- Clean, modular code
- Well-commented functions
- Easy to extend and customize

---

## Next Steps 🚀

1. **Try it now!**
   ```bash
   python app.py
   ```

2. **Upload a sample resume** to test

3. **Customize if needed:**
   - Change colors in `templates/index.html`
   - Modify job matching logic in `app.py`
   - Add database integration

4. **Deploy to production:**
   - Use Gunicorn for production server
   - Deploy to Heroku, AWS, or similar
   - Update API key securely

---

## FAQ ❓

**Q: Can I change the colors?**
A: Yes! Edit the CSS in `templates/index.html`

**Q: How long does it take to get results?**
A: Usually 10-30 seconds depending on API response time

**Q: What file formats are supported?**
A: PDF, TXT, DOC, DOCX

**Q: Can I deploy this online?**
A: Yes! Use Gunicorn or Flask with a cloud provider

**Q: How do I update the Grok API key?**
A: Edit line 20 in `app.py`

---

## Support 💬

For issues, check:
- README.md for detailed documentation
- Error messages in the terminal
- Update all dependencies: `pip install -r requirements.txt --upgrade`

---

Enjoy your Resume Job Predictor! 🎉

Built with ❤️ using Flask & React

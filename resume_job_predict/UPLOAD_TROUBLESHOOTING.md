# 🔧 Resume Upload Troubleshooting Guide

## Problem: "No resume file provided"

This error means the file isn't being sent to the backend correctly. Let's diagnose and fix it!

---

## ✅ Quick Fix - 3 Steps

### Step 1: Start the Flask App
```bash
cd c:\Users\Sai Mani\Desktop\resume_job_predict
python app.py
```

You should see:
```
WARNING in app.flask_sqlalchemy: Failed to initialize Flask-SQLAlchemy extension
 * Running on http://127.0.0.1:5000
```

### Step 2: Test Upload Page
Open your browser and go to:
- **Test page (simple):** http://localhost:5000/test-upload
- **Main app:** http://localhost:5000

### Step 3: Upload a File

**Option A: Use the test upload page (RECOMMENDED)**
1. Go to http://localhost:5000/test-upload
2. Click the upload area or drag-drop `test_resume.txt`
3. Click "Upload Resume"
4. Check the console logs (F12)

**Option B: Use the main app**
1. Go to http://localhost:5000
2. Click "🔍 Find Jobs Now"
3. Drag-drop or click to select `test_resume.txt`
4. Click "🚀 Find My Jobs"

---

## 🐛 Debugging Steps

### Step 1: Check Browser Console (F12)
Open **Developer Tools** → **Console** tab and look for:

```
=== UPLOAD DEBUG START ===
File object: File { name: "test_resume.txt", ... }
File name: test_resume.txt
File size: 1234 bytes
File type: text/plain
...
FormData entries:
  Key: resume Value: File {...}
```

**If you see this, the FRONTEND is working!** ✅

### Step 2: Check Server Terminal

Look for logs like:
```
============================================================
API: /api/upload-resume - POST Request Received
============================================================
Request method: POST
Request content type: multipart/form-data; boundary=----...
Request.files keys: ['resume']

Resume file object: <FileStorage: 'test_resume.txt' ('text/plain')>
Resume file name: test_resume.txt
✓ File received: test_resume.txt
✓ File saved successfully
✓ File size: 1234 bytes
✓ Text extracted: 1234 characters, 156 words
...
✓ SUCCESS: Upload completed successfully
```

**If you see SUCCESS, the problem is FIXED!** ✅

### Step 3: If You See Errors

#### Error: `Request.files keys: []`
- **Problem:** File not being sent
- **Solution:** 
  - Try the test page first: http://localhost:5000/test-upload
  - Make sure you're selecting a valid file

#### Error: `Could not extract text from resume`
- **Problem:** File is empty or corrupted
- **Solution:** 
  - Use `test_resume.txt` instead
  - Make sure the file has at least 50 characters

#### Error: `Failed to save uploaded file`
- **Problem:** Permission issue or `uploads/` folder doesn't exist
- **Solution:** 
  ```bash
  mkdir uploads
  ```

---

## 🧪 Alternative Test Methods

### Test 1: Using Python Script
```bash
python test_upload.py
```

This will send a direct request to the server.

### Test 2: Using cURL
```bash
curl -X POST -F "resume=@test_resume.txt" http://localhost:5000/api/upload-resume
```

---

## 📋 Checklist

- [ ] Flask app is running (`python app.py`)
- [ ] No errors in browser console (F12)
- [ ] `test_resume.txt` exists in the project root
- [ ] File is selected or dropped into upload area
- [ ] File size is under 10MB
- [ ] File format is: PDF, TXT, DOC, or DOCX
- [ ] `uploads/` folder exists in project root
- [ ] Server logs show "✓ File received"

---

## 🚀 Expected Workflow

```
1. Select file
   ↓
2. Frontend sends FormData with file
   ↓
3. Server receives POST request
   ↓
4. Server saves file to uploads/ folder
   ↓
5. Server extracts text from file
   ↓
6. Server runs AI analysis
   ↓
7. Server returns jobs list
   ↓
8. Frontend navigates to results page
```

---

## 💡 Common Issues & Fixes

| Issue | Check | Fix |
|-------|-------|-----|
| "No file provided" | Browser console | Make sure file is selected |
| Empty response | Server logs | Check if `uploads/` folder exists |
| "Could not extract text" | File content | Use `test_resume.txt` |
| Timeout | Network | Flask might be slow, wait 10 sec |
| CORS error | Headers | Should work with CORS enabled |
| File not saved | Permissions | Create `uploads/` folder |

---

## 📞 Getting Help

Run the test page and check:
1. **Browser Console** (F12 → Console)
2. **Server Terminal** (logs)
3. **Server Response** (on test page)

Share the logs from both and I can fix it!

---

## ✨ Success Indicators

When working correctly, you'll see:
- ✅ Green success message
- ✅ Jobs list appears
- ✅ "Analyze My Profile" button enabled
- ✅ No errors in console

# Resume Job Predictor 💼

An AI-powered web application that analyzes user resumes and finds **real job listings** posted in the last 3 days using the Grok API and multiple job board sources.

## Features 🚀

- **AI Resume Analysis**: Uses Grok API to intelligently analyze resumes and extract skills
- **Real Job Search**: Finds actual job listings from multiple sources
- **Recent Jobs Only**: Filters for jobs posted in the last 3 days
- **Direct Job Links**: Get direct application links for each job
- **Company Info**: See company name, location, and salary range
- **Interactive UI**: Beautiful React-based frontend with smooth animations
- **Real-time Processing**: Instant job search and recommendations
- **Mobile Responsive**: Works seamlessly on all devices
- **Multiple File Formats**: Supports PDF, TXT, DOC, DOCX

## Tech Stack 🛠️

### Backend
- **Flask**: Python web framework
- **Flask-CORS**: Cross-Origin Resource Sharing support
- **Grok API**: AI-powered resume analysis
- **Job APIs**: GitHub Jobs, RemoteOK, Stack Overflow, etc
- **PDFPlumber**: PDF text extraction
- **Requests**: HTTP library for API calls

### Frontend
- **React 18**: UI library
- **Vanilla CSS**: Beautiful gradient designs and animations
- **HTML5**: Semantic markup

## Installation & Setup 📦

### 1. Clone the Repository
```bash
cd resume_job_predict
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage 📖

### Step 1: Home Page 🏠
- Visit the home page to learn about the app
- Click "Find Jobs Now" to start

### Step 2: Upload Resume 📤
- Navigate to "Find Jobs" page
- Drag and drop your resume or click to select
- Supported formats: PDF, TXT, DOC, DOCX

### Step 3: Get Real Job Results 🎯
- Wait for the AI to analyze your resume (10-30 seconds)
- View real job openings that match your skills
- All jobs are posted within the last 3 days
- Each job shows:
  - Job title and company
  - Location and salary range
  - Job description
  - How long ago it was posted
  - Direct link to apply
- Each job card shows:
  - Job Title
  - Experience Level (Junior/Mid/Senior)
  - Key Responsibilities
  - Required Skills
  - Estimated Salary Range

## API Endpoints 🔗

### Root Endpoint
```
GET /
```
Returns the main application page

### Upload Resume
```
POST /api/upload-resume
```
- Content-Type: `multipart/form-data`
- Parameter: `resume` (file)
- Returns: JSON with 5 job recommendations

### About Information
```
GET /api/about
```
Returns app information and features

## File Structure 📁

```
resume_job_predict/
├── app.py                    # Flask application & API routes
├── requirements.txt          # Python dependencies
├── package.json             # Node.js dependencies
├── templates/
│   └── index.html          # React app HTML (embedded React code)
├── static/
│   └── app.js              # Standalone React components
├── uploads/                # Uploaded resumes storage
└── README.md               # This file
```

## Configuration ⚙️

### Grok API Key
The Grok API key is configured in `app.py`:
```python
GROK_API_KEY = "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"
```

To use your own API key, update this value in the code.

## Key Features Breakdown 🎯

### 1. **Smart Resume Analysis**
- Extracts skills, experience, and qualifications
- Uses Grok API for intelligent pattern recognition

### 2. **Job Recommendations**
- Returns 5 most relevant positions
- Includes salary ranges and experience levels
- Detailed job descriptions and requirements

### 3. **Beautiful UI**
- Gradient purple background
- Smooth page transitions
- Interactive cards with hover effects
- Responsive navigation bar

### 4. **User-Friendly Upload**
- Drag-and-drop file upload
- Progress indication
- Error handling with helpful messages

## Running on Different Ports

To run on a different port:
```bash
python app.py --port 8000
```

Or modify in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=YOUR_PORT)
```

## Troubleshooting 🔧

### Port Already in Use
```bash
# Change port in app.py or use:
lsof -i :5000
kill -9 <PID>
```

### PDF Extraction Issues
Make sure `pdfplumber` is properly installed:
```bash
pip install pdfplumber --upgrade
```

### API Key Issues
Verify your Grok API key is valid and has sufficient credits.

## Future Enhancements 🌟

- Job board integration (LinkedIn, Indeed, etc.)
- Resume optimization suggestions
- Salary negotiation tips
- Interview preparation resources
- Job alert subscriptions
- User accounts & history

## License 📄

This project is open source and available under the MIT License.

## Support 💬

For issues or questions, please create an issue in the repository.

---

Built with ❤️ using Flask and React

# resume_job_predictor
Resume Job Predictor  Developed a Resume Job Predictor module that allows users to upload their resumes and receive a list of 10–15 relevant job roles. The system extracts key skills and uses an API integration to fetch recently posted job opportunities , This helps users quickly identify suitable job positions aligned with their profile.

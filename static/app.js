// Resume Job Predictor - React App
const e = React.createElement;

// Home Page Component
function HomePage({ onNavigate }) {
  return e('div', { className: 'page home-page' },
    e('div', { className: 'hero' },
      e('h1', null, '🚀 Resume Job Predictor'),
      e('p', { className: 'subtitle' },
        'Discover Your Perfect Career Path with AI'
      ),
      e('button', { 
        className: 'cta-button', 
        onClick: () => onNavigate('upload') 
      }, '🔍 Find Jobs Now')
    ),
    
    e('div', { className: 'how-to-section' },
      e('h2', null, 'How It Works'),
      e('div', { className: 'steps' },
        e('div', { className: 'step' }, '1️⃣ Upload your resume'),
        e('div', { className: 'step' }, '2️⃣ Our AI analyzes your skills & experience'),
        e('div', { className: 'step' }, '3️⃣ Get 5 personalized job recommendations'),
        e('div', { className: 'step' }, '4️⃣ Explore detailed job information')
      )
    ),
    
    e('div', { className: 'features' },
      e('div', { className: 'feature-card' },
        e('div', { className: 'feature-icon' }, '🤖'),
        e('h3', null, 'AI-Powered'),
        e('p', null, 'Uses advanced AI to understand your resume and match it with relevant jobs')
      ),
      e('div', { className: 'feature-card' },
        e('div', { className: 'feature-icon' }, '⚡'),
        e('h3', null, 'Instant Results'),
        e('p', null, 'Get instant job recommendations based on your profile')
      ),
      e('div', { className: 'feature-card' },
        e('div', { className: 'feature-icon' }, '🎯'),
        e('h3', null, 'Personalized'),
        e('p', null, 'Each recommendation is tailored to your unique skills')
      ),
      e('div', { className: 'feature-card' },
        e('div', { className: 'feature-icon' }, '📱'),
        e('h3', null, 'Mobile Friendly'),
        e('p', null, 'Access and explore jobs on any device')
      )
    )
  );
}

// Upload Page Component
function UploadPage({ onNavigate, onJobsFound }) {
  const [file, setFile] = React.useState(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState('');
  const [dragActive, setDragActive] = React.useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setError('');
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError('');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('❌ Please select a file first');
      return;
    }

    console.log('=== UPLOAD DEBUG START ===');
    console.log('File object:', file);
    console.log('File name:', file.name);
    console.log('File size:', file.size);
    console.log('File type:', file.type);

    // Validate file type
    const validTypes = ['.pdf', '.txt', '.doc', '.docx'];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
    
    if (!validTypes.includes(fileExtension)) {
      setError('❌ Invalid file type. Supported: PDF, TXT, DOC, DOCX');
      return;
    }

    // Validate file size (max 10MB)
    const maxSize = 10 * 1024 * 1024;
    if (file.size > maxSize) {
      setError('❌ File is too large. Maximum size: 10MB');
      return;
    }

    setLoading(true);
    setError('');

    try {
      console.log('Creating FormData...');
      const formData = new FormData();
      formData.append('resume', file);

      // Debug: Check FormData contents
      console.log('FormData entries:');
      for (let pair of formData.entries()) {
        console.log('  Key:', pair[0], 'Value:', pair[1]);
      }

      console.log('Sending POST request to /api/upload-resume');
      
      const response = await fetch('/api/upload-resume', {
        method: 'POST',
        body: formData
      });

      console.log('Response status:', response.status);
      console.log('Response headers:', response.headers);

      const data = await response.json();
      console.log('Response data:', data);

      if (!response.ok) {
        throw new Error(data.error || `Upload failed (Status: ${response.status})`);
      }

      if (data.jobs && data.jobs.length > 0) {
        console.log('Upload successful! Found', data.jobs.length, 'jobs');
        console.log('=== UPLOAD DEBUG END (SUCCESS) ===');
        onJobsFound(data.jobs);
        onNavigate('results');
      } else {
        setError('⚠️ No jobs found. Please try another resume.');
        setLoading(false);
      }
    } catch (err) {
      console.error('❌ Upload error:', err);
      console.error('Error stack:', err.stack);
      console.log('=== UPLOAD DEBUG END (ERROR) ===');
      setError(`❌ ${err.message || 'Error uploading resume. Please try again.'}`);
      setLoading(false);
    }
  };

  return e('div', { className: 'page upload-page' },
    e('div', { className: 'upload-card' },
      e('h2', null, '📄 Upload Your Resume'),
      
      error && e('div', { className: 'error-message' }, error),
      
      e('div', {
        className: `upload-zone ${dragActive ? 'dragging' : ''}`,
        onDragEnter: handleDrag,
        onDragLeave: handleDrag,
        onDragOver: handleDrag,
        onDrop: handleDrop,
        onClick: () => document.getElementById('resume-input').click()
      },
        file ? 
          e('div', null,
            e('p', { style: { fontSize: '1.5rem' } }, '✅'),
            e('p', null, 'File selected:'),
            e('div', { className: 'file-name' }, file.name)
          ) :
          e('div', null,
            e('p', { style: { fontSize: '2rem' } }, '📤'),
            e('p', null, 'Drag and drop your resume here'),
            e('p', null, 'or'),
            e('p', { className: 'highlight' }, 'Click to select')
          )
      ),
      
      e('input', {
        id: 'resume-input',
        type: 'file',
        accept: '.pdf,.txt,.doc,.docx',
        onChange: handleFileChange,
        style: { display: 'none' }
      }),
      
      e('p', { style: { textAlign: 'center', color: '#999', fontSize: '0.9rem', marginTop: '1rem' } },
        'Supported formats: PDF, TXT, DOC, DOCX'
      ),
      
      e('button', {
        className: 'upload-button',
        onClick: handleUpload,
        disabled: loading || !file
      }, loading ? 'Processing...' : '🚀 Find My Jobs')
    )
  );
}

// Results Page Component
function ResultsPage({ jobs, onNavigate }) {
  const [showAnalytics, setShowAnalytics] = React.useState(false);
  
  const getExperienceLevelClass = (level) => {
    const lower = level.toLowerCase();
    if (lower.includes('junior')) return 'junior';
    if (lower.includes('senior')) return 'senior';
    return 'mid';
  };

  const handleAnalyze = () => {
    setShowAnalytics(true);
  };

  return e('div', { className: 'page results-page' },
    e('button', { 
      className: 'back-button',
      onClick: () => onNavigate('upload')
    }, '← Back to Upload'),
    
    e('div', { className: 'results-header' },
      e('h2', null, '🎉 Your Job Recommendations'),
      e('p', null, `We found ${jobs.length} positions that match your profile`),
      e('button', {
        className: 'analyze-button',
        onClick: handleAnalyze
      }, '📊 Analyze My Profile')
    ),
    
    showAnalytics && e(AnalyticsPage, { jobs: jobs, onClose: () => setShowAnalytics(false) }),
    
    e('div', { className: 'results-grid' },
      jobs.map((job, index) =>
        e('div', { className: 'job-card', key: index },
          e('div', { className: 'job-title' }, job.title),
          
          e('div', {
            className: `experience-level ${getExperienceLevelClass(job.title)}`
          }, 'Position'),
          
          e('div', { className: 'job-section' },
            e('div', { className: 'job-section-title' }, 'Company'),
            e('div', { className: 'job-content' }, job.company)
          ),
          
          e('div', { className: 'job-section' },
            e('div', { className: 'job-section-title' }, 'Description'),
            e('div', { className: 'job-content' }, job.description)
          ),
          
          e('div', { className: 'job-section' },
            e('div', { className: 'job-section-title' }, 'Match Percentage'),
            e('div', { className: 'match-percentage' }, 
              e('div', { className: 'percentage-bar' },
                e('div', { 
                  className: 'percentage-fill',
                  style: { width: `${job.match_percentage}%` }
                })
              ),
              e('div', null, `${job.match_percentage}%`)
            )
          ),

          e('div', { className: 'salary-range' },
            job.salary_range || 'Competitive Salary'
          ),
          
          e('a', {
            className: 'job-link-button',
            href: job.job_link,
            target: '_blank',
            rel: 'noopener noreferrer'
          }, '🔗 View Job')
        )
      )
    )
  );
}

// Analytics Page Component
function AnalyticsPage({ jobs, onClose }) {
  const [analytics, setAnalytics] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState('');

  React.useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const response = await fetch('/api/analyze-resume');
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to generate analytics');
      }
      
      setAnalytics(data.analytics);
      setLoading(false);
    } catch (err) {
      setError(err.message || 'Error generating analytics');
      setLoading(false);
    }
  };

  if (loading) {
    return e('div', { className: 'analytics-overlay' },
      e('div', { className: 'analytics-modal' },
        e('div', { className: 'analytics-close' },
          e('button', { onClick: onClose }, '✕')
        ),
        e('div', { style: { textAlign: 'center', padding: '2rem' } },
          e('p', null, '⏳ Generating your analytics...')
        )
      )
    );
  }

  if (error) {
    return e('div', { className: 'analytics-overlay' },
      e('div', { className: 'analytics-modal' },
        e('div', { className: 'analytics-close' },
          e('button', { onClick: onClose }, '✕')
        ),
        e('div', { style: { textAlign: 'center', padding: '2rem', color: '#e74c3c' } },
          e('p', null, `❌ ${error}`)
        )
      )
    );
  }

  return e('div', { className: 'analytics-overlay' },
    e('div', { className: 'analytics-modal' },
      e('div', { className: 'analytics-close' },
        e('button', { onClick: onClose }, '✕')
      ),
      
      e('h2', { className: 'analytics-title' }, '📊 Your Resume Analytics'),
      
      // Resume Summary
      analytics.resume_summary && e('div', { className: 'chart-container full-width' },
        e('h3', null, '📋 Resume Overview'),
        e('img', { src: `data:image/png;base64,${analytics.resume_summary}`, alt: 'Resume Summary' })
      ),
      
      // Main Analytics Sections
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '🎯 Key Metrics')
      ),
      
      e('div', { className: 'analytics-grid' },
        e('div', { className: 'metric-card' },
          e('div', { className: 'metric-icon' }, '📅'),
          e('div', { className: 'metric-value' }, `${analytics.years_of_experience}`),
          e('div', { className: 'metric-label' }, 'Years Experience')
        ),
        e('div', { className: 'metric-card' },
          e('div', { className: 'metric-icon' }, '💻'),
          e('div', { className: 'metric-value' }, `${analytics.skills.length}`),
          e('div', { className: 'metric-label' }, 'Total Skills')
        ),
        e('div', { className: 'metric-card' },
          e('div', { className: 'metric-icon' }, '🎓'),
          e('div', { className: 'metric-value' }, `${analytics.education.length}`),
          e('div', { className: 'metric-label' }, 'Qualifications')
        ),
        e('div', { className: 'metric-card' },
          e('div', { className: 'metric-icon' }, '🏢'),
          e('div', { className: 'metric-value' }, `${analytics.internships.length}`),
          e('div', { className: 'metric-label' }, 'Positions')
        ),
        e('div', { className: 'metric-card' },
          e('div', { className: 'metric-icon' }, '📜'),
          e('div', { className: 'metric-value' }, `${analytics.certifications.length}`),
          e('div', { className: 'metric-label' }, 'Certifications')
        ),
        e('div', { className: 'metric-card' },
          e('div', { className: 'metric-icon' }, '🚀'),
          e('div', { className: 'metric-value' }, `${analytics.projects.length}`),
          e('div', { className: 'metric-label' }, 'Projects')
        )
      ),
      
      // Personal Information
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '👤 Personal Profile')
      ),
      
      e('div', { className: 'analytics-grid-2col' },
        analytics.experience_timeline && e('div', { className: 'chart-container' },
          e('h3', null, '⏱️ Experience Timeline'),
          e('img', { src: `data:image/png;base64,${analytics.experience_timeline}`, alt: 'Experience' })
        ),
        analytics.languages_chart && e('div', { className: 'chart-container' },
          e('h3', null, '🌍 Languages'),
          e('img', { src: `data:image/png;base64,${analytics.languages_chart}`, alt: 'Languages' })
        )
      ),
      
      // Education Section
      analytics.education && analytics.education.length > 0 && e('div', { className: 'analytics-section' },
        e('h3', { className: 'section-title' }, '📚 Education Background'),
        e('div', { className: 'details-grid' },
          analytics.education.map(edu => 
            e('div', { className: 'detail-card' , key: edu.degree + edu.institution},
              e('div', { className: 'detail-label' }, edu.degree),
              e('div', { className: 'detail-value' }, edu.field),
              e('div', { className: 'detail-info' }, edu.institution),
              edu.year && e('div', { className: 'detail-info' }, `Graduated: ${edu.year}`)
            )
          )
        )
      ),
      
      // Skills Section
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '💪 Skills & Expertise')
      ),
      
      e('div', { className: 'analytics-grid-2col' },
        analytics.technical_skills_chart && e('div', { className: 'chart-container' },
          e('h3', null, '🔧 Technical Skills'),
          e('img', { src: `data:image/png;base64,${analytics.technical_skills_chart}`, alt: 'Technical Skills' })
        ),
        analytics.soft_skills_chart && e('div', { className: 'chart-container' },
          e('h3', null, '💪 Soft Skills'),
          e('img', { src: `data:image/png;base64,${analytics.soft_skills_chart}`, alt: 'Soft Skills' })
        )
      ),
      
      e('div', { className: 'analytics-grid-2col' },
        analytics.skills_breakdown && e('div', { className: 'chart-container' },
          e('h3', null, '🛠️ Skills by Category'),
          e('img', { src: `data:image/png;base64,${analytics.skills_breakdown}`, alt: 'Skills Breakdown' })
        ),
        analytics.specializations_chart && e('div', { className: 'chart-container' },
          e('h3', null, '🎯 Specializations'),
          e('img', { src: `data:image/png;base64,${analytics.specializations_chart}`, alt: 'Specializations' })
        )
      ),
      
      // Professional Experience
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '💼 Professional Experience')
      ),
      
      analytics.internships_chart && e('div', { className: 'chart-container full-width' },
        e('h3', null, '💼 Work Experience & Internships'),
        e('img', { src: `data:image/png;base64,${analytics.internships_chart}`, alt: 'Internships' })
      ),
      
      analytics.internships && analytics.internships.length > 0 && e('div', { className: 'analytics-section' },
        e('h3', { className: 'section-title' }, '📍 Experience Details'),
        e('div', { className: 'details-grid' },
          analytics.internships.map(exp => 
            e('div', { className: 'detail-card experience-card', key: exp.title + exp.company },
              e('div', { className: 'detail-label' }, exp.title),
              e('div', { className: 'detail-value' }, `@ ${exp.company}`),
              e('div', { className: 'detail-info' }, `${exp.duration} - ${exp.type}`)
            )
          )
        )
      ),
      
      // Projects & Achievements
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '🚀 Projects & Achievements')
      ),
      
      e('div', { className: 'analytics-grid-2col' },
        analytics.projects_chart && e('div', { className: 'chart-container' },
          e('h3', null, '🚀 Notable Projects'),
          e('img', { src: `data:image/png;base64,${analytics.projects_chart}`, alt: 'Projects' })
        ),
        analytics.achievements_chart && e('div', { className: 'chart-container' },
          e('h3', null, '⭐ Key Achievements'),
          e('img', { src: `data:image/png;base64,${analytics.achievements_chart}`, alt: 'Achievements' })
        )
      ),
      
      // Certifications
      analytics.certifications_chart && e('div', { className: 'chart-container full-width' },
        e('h3', null, '🏆 Certifications & Credentials'),
        e('img', { src: `data:image/png;base64,${analytics.certifications_chart}`, alt: 'Certifications' })
      ),
      
      // Job Market
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '💼 Job Market Intelligence')
      ),
      
      e('div', { className: 'analytics-grid-2col' },
        analytics.match_chart && e('div', { className: 'chart-container' },
          e('h3', null, '🎯 Job Match %'),
          e('img', { src: `data:image/png;base64,${analytics.match_chart}`, alt: 'Match Chart' })
        ),
        analytics.salary_chart && e('div', { className: 'chart-container' },
          e('h3', null, '💰 Salary Ranges'),
          e('img', { src: `data:image/png;base64,${analytics.salary_chart}`, alt: 'Salary Chart' })
        )
      ),
      
      e('div', { className: 'analytics-grid-2col' },
        analytics.level_chart && e('div', { className: 'chart-container' },
          e('h3', null, '🏢 Experience Levels'),
          e('img', { src: `data:image/png;base64,${analytics.level_chart}`, alt: 'Level Chart' })
        ),
        analytics.skills_pie && e('div', { className: 'chart-container' },
          e('h3', null, '📊 Skills Distribution'),
          e('img', { src: `data:image/png;base64,${analytics.skills_pie}`, alt: 'Skills Pie' })
        )
      ),
      
      // Resume Strength Score
      e('div', { className: 'analytics-section-divider' },
        e('h2', null, '📈 Overall Assessment')
      ),
      
      analytics.skills_score && e('div', { className: 'chart-container full-width' },
        e('h3', null, '📈 Skills Proficiency Assessment'),
        e('img', { src: `data:image/png;base64,${analytics.skills_score}`, alt: 'Skills Score' })
      )
    )
  );
}

// Main App Component
function App() {
  const [currentPage, setCurrentPage] = React.useState('home');
  const [jobs, setJobs] = React.useState([]);

  const handleNavigate = (page) => {
    setCurrentPage(page);
  };

  const handleJobsFound = (foundJobs) => {
    setJobs(foundJobs);
  };

  return e('div', { className: 'app-container' },
    // Navigation Bar
    e('nav', null,
      e('div', { className: 'nav-brand' }, '💼 Resume Job Predictor'),
      e('div', { className: 'nav-links' },
        e('button', {
          className: currentPage === 'home' ? 'active' : '',
          onClick: () => handleNavigate('home')
        }, '🏠 Home'),
        e('button', {
          className: currentPage === 'upload' ? 'active' : '',
          onClick: () => handleNavigate('upload')
        }, '📤 Find Jobs'),
        e('button', {
          className: currentPage === 'results' ? 'active' : '',
          onClick: () => handleNavigate('results'),
          disabled: jobs.length === 0
        }, '💼 Results')
      )
    ),
    
    // Main Content
    e('div', { className: 'main-content' },
      currentPage === 'home' && e(HomePage, { onNavigate: handleNavigate }),
      currentPage === 'upload' && e(UploadPage, { 
        onNavigate: handleNavigate,
        onJobsFound: handleJobsFound
      }),
      currentPage === 'results' && e(ResultsPage, { 
        jobs: jobs,
        onNavigate: handleNavigate
      })
    )
  );
}

// Render App
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(React.createElement(App));

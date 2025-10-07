# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a data quality diagnosis web application that analyzes CSV and Excel files to assess data quality metrics. The application provides comprehensive data quality reports with interactive visualizations and AI-powered insights.

### Core Features

- **File Upload**: Support for CSV and Excel file uploads
- **Data Quality Analysis**:
  - Data column analysis
  - Data type validation
  - Duplicate detection
  - Format inconsistency identification
  - Missing value analysis
  - Outlier detection
  - Correlation analysis
- **AI Integration**: Support for multiple LLM providers (ChatGPT, Gemini, Claude) via API keys
- **Interactive Visualization**: Dynamic charts and graphs for data quality metrics
- **Report Generation**: PDF export functionality for analysis results
- **Language**: English UI for global accessibility

### Technology Stack

- **Frontend**: Streamlit (Modern Python web framework)
- **Backend**: Python with data analysis libraries (Pandas, NumPy)
- **Data Visualization**: Plotly, Seaborn, Matplotlib
- **AI Integration**: API clients for OpenAI, Google Gemini, Anthropic Claude
- **File Processing**: Support for CSV, Excel formats (openpyxl, xlrd)
- **Report Export**: ReportLab for PDF generation
- **API Framework**: Flask + Flask-CORS (for backend API)

### Architecture

The application follows a modular structure:
- Data ingestion and validation layer
- Data quality analysis engine (`DataQualityAnalyzer` class)
- AI integration module (`LLMAnalyzer` class)
- Visualization and reporting components
- User interface with file upload and configuration

### File Structure
```
Data Quality/
├── streamlit_app.py        # Main Streamlit application (Primary)
├── backend_app.py          # Flask API backend
├── final_index.html        # Frontend HTML (optional)
├── requirements.txt        # Python dependencies
├── CLAUDE.md              # Project documentation
├── test_*.csv             # Sample test data files
└── [legacy files]         # Old versions (to be cleaned up)
```

## Development Commands

### Local Development
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the Streamlit application (Main App)
streamlit run streamlit_app.py

# Run the Flask backend (Optional - for API mode)
python backend_app.py

# Access the Streamlit app
# Open browser to http://localhost:8501
```

### Testing
```bash
# Test with sample data files
streamlit run streamlit_app.py
# Then upload: test_data.csv, test_mixed_data.csv, or sample_clean.csv
```

## Deployment

### Deployment Options

This application can be deployed via **Vercel** or **Streamlit Cloud** with GitHub integration.

---

### Option 1: Vercel Deployment (Recommended for API-first)

This application is designed for deployment via **Vercel** with GitHub integration.

#### Deployment Workflow
1. **GitHub Repository**: Code is maintained and versioned in GitHub
2. **Vercel Integration**: Automatic deployment triggered by GitHub commits
3. **Environment Variables**: API keys managed via Vercel environment variables
4. **Production URL**: Deployed to Vercel's global CDN

#### Vercel Configuration

The `vercel.json` file in the project root:
```json
{
  "version": 2,
  "builds": [
    {
      "src": "streamlit_app.py",
      "use": "@vercel/python",
      "config": {
        "maxLambdaSize": "15mb",
        "runtime": "python3.9"
      }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "streamlit_app.py"
    }
  ]
}
```

#### Environment Variables (Vercel)
Set these in Vercel dashboard (Settings > Environment Variables):
- `OPENAI_API_KEY` (optional)
- `GOOGLE_API_KEY` (optional)
- `ANTHROPIC_API_KEY` (optional)

#### Deployment Steps
1. Push code to GitHub repository
2. Import project in Vercel dashboard
3. Connect GitHub repository to Vercel
4. Configure environment variables in Vercel dashboard
5. Deploy automatically on push to main branch

#### Important Notes for Vercel
- **Python Version**: Ensure Python 3.9+ compatibility
- **Dependencies**: All dependencies must be in `requirements.txt`
- **File Uploads**: Limited to Vercel's 4.5MB body size limit
- **Serverless**: Streamlit may need adaptation for serverless environment
- **Alternative**: Consider deploying Flask backend separately if Streamlit has issues

---

### Option 2: Streamlit Cloud Deployment (Recommended for Streamlit Apps)

**Streamlit Cloud** is the easiest way to deploy Streamlit applications.

#### Advantages
- ✅ Native Streamlit support (no adaptation needed)
- ✅ Free tier available
- ✅ Automatic HTTPS
- ✅ Easy secret management
- ✅ GitHub integration
- ✅ Automatic rebuilds on push

#### Deployment Steps

1. **Prepare Repository**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

2. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file: `streamlit_app.py`
   - Click "Deploy"

3. **Configure Secrets** (Optional - for AI features)
   - Go to App Settings > Secrets
   - Add your API keys in TOML format:
   ```toml
   OPENAI_API_KEY = "your-key-here"
   GOOGLE_API_KEY = "your-key-here"
   ANTHROPIC_API_KEY = "your-key-here"
   ```

4. **Access Your App**
   - Your app will be available at: `https://<your-app-name>.streamlit.app`

#### Required Files for Streamlit Cloud
- ✅ `requirements.txt` - Python dependencies
- ✅ `packages.txt` - System packages (optional)
- ✅ `.streamlit/config.toml` - Streamlit configuration (optional)

#### Streamlit Cloud Configuration

The `.streamlit/config.toml` file:
```toml
[theme]
primaryColor = "#6366f1"
backgroundColor = "#f8fafc"
secondaryBackgroundColor = "#e2e8f0"
textColor = "#1f2937"

[server]
headless = true
enableCORS = false
```

---

### Deployment Comparison

| Feature | Vercel | Streamlit Cloud |
|---------|--------|-----------------|
| Setup Difficulty | Medium | Easy |
| Streamlit Support | Requires adaptation | Native |
| Free Tier | Yes | Yes |
| Custom Domain | Yes (paid) | Yes (paid) |
| File Upload Limit | 4.5MB | Larger |
| Build Time | Fast | Medium |
| Best For | API backends | Streamlit apps |

**Recommendation**: Use **Streamlit Cloud** for easier deployment of this Streamlit-based application.

## Development Status

Core application framework completed with:
- ✅ Streamlit-based web interface
- ✅ File upload functionality (CSV/Excel)
- ✅ Data quality analysis engine
- ✅ Interactive visualizations (Plotly charts)
- ✅ Korean UI support with modern design
- ✅ AI integration (OpenAI, Gemini, Claude, Demo mode)
- ✅ PDF report generation (ReportLab)
- ✅ Flask backend API (alternative deployment option)
- 🔄 Code cleanup and consolidation (in progress)
- 🔄 Vercel deployment configuration (pending)
- 🔄 Enhanced data quality metrics (planned)

## Key Requirements

- Secure API key management for LLM providers
- Robust file processing for various data formats and encodings
- Responsive web interface with **English UI** (for global accessibility)
- Comprehensive data quality metrics calculation
- Interactive data visualization components (Plotly)
- PDF report generation with professional formatting
- GitHub version control
- Vercel deployment compatibility
- Environment variable management for production

## UI Language Policy

**IMPORTANT**: All user-facing UI text must be in **English**.

- ✅ Use English for all UI labels, buttons, messages, and descriptions
- ✅ Use English for chart titles, axis labels, and tooltips
- ✅ Use English for error messages and notifications
- ✅ Use English for AI-generated insights and recommendations
- ✅ Use English for PDF report content
- ❌ Do NOT use Korean or other languages in the UI
- 📝 Code comments and internal documentation can be in English
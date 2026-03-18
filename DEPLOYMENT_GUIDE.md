# Deployment Guide

## GitHub Repository Setup

### Step 1: Create Repo on GitHub
1. Go to https://github.com/new
2. Repository name: `marketing-roi-analysis`
3. Description: `Marketing Channel ROI & Funnel Analysis - Compute CAC, ROAS, and conversion rates across 5 channels`
4. Make it **Public**
5. Click "Create repository"

### Step 2: Push Your Code

```bash
cd /Users/feta/Codes/marketing-roi-analysis
git remote add origin https://github.com/Swethavenk79/marketing-roi-analysis.git
git branch -M main
git push -u origin main
```

### Step 3: Deploy to Streamlit Cloud (FREE)

1. Go to https://streamlit.io/cloud
2. Sign in with GitHub
3. Click "New app"
4. Select repository: `Swethavenk79/marketing-roi-analysis`
5. Main file path: `dashboard/streamlit_app.py`
6. Click "Deploy"

Your app will be live at: `https://marketing-roi-analysis-swethavenk79.streamlit.app`

### Step 4: Update Portfolio

Update your portfolio MDX file with the live Streamlit URL once deployed.

## Repository URL
https://github.com/Swethavenk79/marketing-roi-analysis

## Streamlit Live Demo URL (after deploy)
https://marketing-roi-analysis-swethavenk79.streamlit.app

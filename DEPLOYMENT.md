# TravelBuddy AI - Deployment Guide

## 🚀 Deploy to Google Cloud (Bonus +5 Points)

This guide shows how to deploy TravelBuddy AI to Google Cloud Run for the bonus points in the Kaggle Capstone.

---

## Prerequisites

1. Google Cloud account (free tier available)
2. `gcloud` CLI installed
3. Docker installed (optional, Cloud Run can build for you)

---

## Option 1: Deploy with Cloud Run (Easiest)

### Step 1: Create Dockerfile

```dockerfile
# Use Python 3.9 slim image
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy requirements first (for layer caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create data directory
RUN mkdir -p data

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the application
CMD ["python", "main.py"]
```

### Step 2: Create `.dockerignore`

```
__pycache__
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv
.env
.git
.gitignore
*.db
*.sqlite
data/
README.md
SETUP.md
DEPLOYMENT.md
```

### Step 3: Deploy to Cloud Run

```bash
# Login to Google Cloud
gcloud auth login

# Set your project
gcloud config set project YOUR_PROJECT_ID

# Deploy to Cloud Run (auto-builds Docker image)
gcloud run deploy travelbuddy-ai \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --timeout 300
```

### Step 4: Set Environment Variables

After deployment:

```bash
# Set Gemini API key
gcloud run services update travelbuddy-ai \
  --set-env-vars GEMINI_API_KEY=your_actual_api_key_here \
  --region us-central1
```

Or use Cloud Console:
1. Go to [Cloud Run Console](https://console.cloud.google.com/run)
2. Click on `travelbuddy-ai` service
3. Click "Edit & Deploy New Revision"
4. Add environment variable: `GEMINI_API_KEY`
5. Deploy

---

## Option 2: Deploy with Streamlit (Web UI)

For a better user experience, create a web interface:

### Create `app_streamlit.py`:

```python
import streamlit as st
from agents.travel_agents import CoordinatorAgent

st.set_page_config(page_title="TravelBuddy AI", page_icon="✈️")

st.title("🌍 TravelBuddy AI - Travel Planning Assistant")

# Initialize agent
if 'coordinator' not in st.session_state:
    st.session_state.coordinator = CoordinatorAgent()

# User input
user_input = st.text_input("What trip would you like to plan?", 
                           placeholder="Plan a 4-day trip to Vietnam")

origin = st.text_input("Where are you flying from?", value="New York")

if st.button("Plan My Trip"):
    with st.spinner("🤖 Planning your perfect trip..."):
        trip_plan = st.session_state.coordinator.process_request(user_input, origin)
        
        # Display results
        st.success("✨ Your trip is ready!")
        
        # Budget summary
        st.header("💰 Budget Summary")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Budget", f"${trip_plan.get('total_budget', 0):.2f}")
        col2.metric("Estimated Cost", f"${trip_plan['estimated_cost']:.2f}")
        remaining = trip_plan.get('total_budget', 0) - trip_plan['estimated_cost']
        col3.metric("Remaining", f"${remaining:.2f}")
        
        # Flights
        st.header("✈️ Flight Options")
        for flight in trip_plan['flights'][:3]:
            st.info(f"**{flight['airline']}** - ${flight['price_per_person']:.2f}/person")
        
        # Hotels
        st.header("🏨 Hotel Options")
        for hotel in trip_plan['hotels'][:3]:
            st.info(f"**{hotel['name']}** - ${hotel['price_per_night']:.2f}/night")
        
        # Itinerary
        st.header("📅 Daily Itinerary")
        for day in trip_plan['itinerary']:
            with st.expander(f"Day {day['day_number']}"):
                for activity in day['activities']:
                    st.write(f"• {activity['name']}")
```

### Update `requirements.txt`:

```txt
streamlit>=1.28.0
```

### Deploy Streamlit App:

```bash
gcloud run deploy travelbuddy-ai-web \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --command "streamlit run app_streamlit.py --server.port 8080"
```

---

## Option 3: Deploy with Agent Engine

### Create agent configuration:

```yaml
# agent_config.yaml
agent:
  name: travelbuddy-ai
  version: 1.0.0
  runtime: python39
  
  agents:
    - name: coordinator
      type: orchestrator
      model: gemini-2.0-flash
      
    - name: input_understanding
      type: processor
      model: gemini-2.0-flash
      temperature: 0.3
      
    - name: flight_search
      type: tool_user
      model: gemini-2.0-flash
      tools:
        - flight_search
        
    - name: hotel_search
      type: tool_user
      model: gemini-2.0-flash
      tools:
        - hotel_search
        
    - name: itinerary
      type: generator
      model: gemini-2.0-flash

  tools:
    - name: flight_search
      type: custom
      source: tools/search_tools.py:FlightSearchTool
      
    - name: hotel_search
      type: custom
      source: tools/search_tools.py:HotelSearchTool
```

### Deploy to Agent Engine:

```bash
gcloud agent-engine deploy \
  --config agent_config.yaml \
  --region us-central1
```

---

## Testing Your Deployment

### Test CLI version:

```bash
# Get the service URL
gcloud run services describe travelbuddy-ai \
  --region us-central1 \
  --format 'value(status.url)'

# The service will run in the background
# Check logs:
gcloud run logs read travelbuddy-ai --region us-central1
```

### Test Streamlit version:

Visit the URL provided after deployment, should look like:
```
https://travelbuddy-ai-web-xxxxx-uc.a.run.app
```

---

## Costs (Google Cloud Free Tier)

- **Cloud Run**: 2 million requests/month free
- **Cloud Storage**: 5GB free
- **Gemini API**: Check current quotas

TravelBuddy AI should fit within free tier for demonstration purposes!

---

## Troubleshooting

### Build fails
```bash
# Check logs
gcloud builds log --region us-central1

# Test Docker locally
docker build -t travelbuddy-ai .
docker run -e GEMINI_API_KEY=your_key travelbuddy-ai
```

### Service crashes
```bash
# Check runtime logs
gcloud run logs tail travelbuddy-ai --region us-central1

# Check for missing env vars
gcloud run services describe travelbuddy-ai --region us-central1
```

---

## Documentation for Writeup

Include in your Kaggle writeup:

**Deployment Section:**
```
The agent has been deployed to Google Cloud Run at:
[Your service URL]

Deployment demonstrates:
- Containerization with Docker
- Cloud-based runtime
- Environment variable management
- Scalable architecture
- Production-ready configuration

Deployment code is available in the repository with full instructions
in DEPLOYMENT.md
```

---

## Screenshots for Writeup

Take screenshots of:
1. Cloud Run service dashboard
2. Running application logs
3. Successful request/response
4. Environment variables configured
5. Deployment history

---

**This completes your deployment for +5 bonus points! 🎉**

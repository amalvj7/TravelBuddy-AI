# TravelBuddy AI - Quick Setup Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Get Your Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy your API key

### Step 2: Configure Environment
```bash
# Navigate to project
cd d:\Kaggle\Capstone_project\travelbuddy-ai

# Create .env file from template
copy .env.example .env

# Edit .env and paste your API key
notepad .env
```

In `.env`, replace `your_gemini_api_key_here` with your actual API key:
```
GEMINI_API_KEY=AIzaSyC...your_actual_key_here
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run TravelBuddy AI!
```bash
python main.py
```

---

## 📝 Usage

Once running, you'll see:
```
🌍 Welcome to TravelBuddy AI! ✈️

What trip would you like to plan?
```

### Example Inputs

**Simple:**
```
Plan a 4-day trip to Vietnam
```

**With Budget:**
```
I want to go to Bali for a week, budget $2000
```

**Detailed:**
```
Plan a romantic 5-day getaway to Paris in spring for 2 people
```

**Adventure:**
```
7-day adventure trip to Iceland, love hiking and nature
```

---

## 🎯 What You'll Get

For each trip request, TravelBuddy AI provides:

✅ **Flight Options** (Top 3-5)
- Airlines, prices, duration
- Direct vs. connecting flights
- Best value recommendations

✅ **Hotel Options** (Top 3-5)
- Ratings, prices, locations
- Amenities comparison
- Distance from city center

✅ **Daily Itinerary**
- Morning, afternoon, evening activities
- Restaurant suggestions
- Estimated costs per day
- Travel tips

✅ **Budget Breakdown**
- Flights cost
- Accommodation cost
- Activities & food cost
- Total estimated cost
- Budget remaining

---

## 🛠️ Troubleshooting

### "Error: GEMINI_API_KEY not found"
- Make sure you created `.env` file
- Check that your API key is correctly pasted
- No spaces or quotes around the key

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt --upgrade
```

### "Database error"
- The `data/` folder will be auto-created
- Make sure you have write permissions

---

## 🎥 Demo Video Script (For Bonus Points)

### 1. Introduction (30s)
"Hi! I'm demonstrating TravelBuddy AI, an intelligent travel planning assistant built for the Kaggle Google Agentic AI Capstone."

### 2. Problem Statement (30s)
"Planning trips is overwhelming - you need to search flights on one site, hotels on another, research activities, manage budgets... It takes hours!"

### 3. Solution Demo (90s)
"Watch this. I simply say 'Plan a 4-day trip to Vietnam'..."
[Show the AI processing]
[Show the complete trip plan output]
"In 30 seconds, I have flights, hotels, a complete itinerary, and budget breakdown!"

### 4. Architecture (30s)
"Behind the scenes, 5 specialized AI agents work together:
- Input Agent extracts my intent using Gemini
- Flight and Hotel Agents search options
- Itinerary Agent creates daily plans
- Coordinator orchestrates everything"

### 5. Conclusion (30s)
"TravelBuddy AI demonstrates multi-agent systems, custom tools, and persistent memory - all powered by Google Gemini. Thanks for watching!"

---

## 📤 Kaggle Submission Checklist

Before submitting:

- [ ] Test the application end-to-end
- [ ] Update README with your name and links
- [ ] Remove any hardcoded API keys
- [ ] Test installation on fresh environment
- [ ] Create demonstration video (optional +10 points)
- [ ] Prepare writeup (max 1500 words)
- [ ] Include GitHub repo link or Kaggle notebook

---

## 📊 Project Stats

**Lines of Code**: ~1,500
**Agents**: 5 specialized agents
**Tools**: 4 custom tools
**Database Tables**: 3 tables
**Dependencies**: 8 packages
**Development Time**: 2-3 days

---

## 🎓 Key Concepts Demonstrated

1. ✅ **Multi-Agent System** - 5 coordinated agents
2. ✅ **Custom Tools** - Flight, hotel, activity search
3. ✅ **Memory/Persistence** - SQLite database
4. ✅ **Gemini Integration** - All agents use Gemini
5. ✅ **Structured Output** - Pydantic schemas
6. ✅ **Session Management** - User context tracking

---

**Good luck with your submission! 🚀**

# Autonomous Job Finder 🕵️‍♂️💼

An entirely local, privacy-first AI agent that autonomously crawls the web to find job postings matching your highly specific criteria. Equipped with a stunning glassmorphism dashboard, it prevents duplications, filters out side-bar noise, and acts as your own personal recruitment screener.

## 🎯 What This Project Does

The traditional job hunt is tedious. This application takes your target location, preferred programming language, and your exact experience level, and physically browses Google Search for you in the background. It rips through job boards (like LinkedIn, Indeed, etc.), reads the raw HTML of the job postings, and uses a local Large Language Model (Llama 3.1) to intelligently verify if the job is *actually* a match for your constraints. 

## ✨ Primary Features & Capabilities

- **Autonomous Background Crawler:** Powered by Python and Playwright, the scraper hooks into your local Chrome browser state, automatically paginates through search engines, and hunts for relevant job links.
- **Local AI Parsing:** Uses `Ollama` running `ministral-3:8b` heavily prompted to act as a strict recruiter. It ignores "Similar Jobs" and "Recommended Roles" in the sidebars to prevent hallucinated titles, ensuring you are seeing the *primary* job on the page.
- **Smart De-duplication:** Automatically strips hidden affiliate tracking parameters from URLs so you never get shown the exact same job twice.
- **Premium User Interface:** A Vite+React frontend leveraging Vanilla CSS to create a beautiful, modern Dark-Mode environment with micro-animations.
- **Vault System:** Move jobs back and forth between an active discovery view and a "Saved Vault", tracking which applications you have applied to safely in a local JSON database without fear of losing them.

## 🚀 How to Use This Project

### Prerequisites
1. **Ollama:** Must be installed on your PC with the `ministral-3:8b` model downloaded (`ollama run ministral-3:8b`).
2. **Environment:** You must have Node.js and Python installed.

### Running The App
I've included a specialized batch launcher for Windows!

1. Navigate to the root directory `job_finder`.
2. Double-click the **`start.bat`** file.
3. This process will launch two terminals side-by-side:
   - Your Python FastAPI Backend + Web Scraper (`localhost:8000`)
   - Your React/Vite Frontend UI (`localhost:5173`)
4. Open your web browser to **[http://localhost:5173/](http://localhost:5173/)**.
5. Input your criteria, hit **Initialize Search**, and let Llama hunt for you! 

### Troubleshooting
- *Chromium closes immediately?:* Make sure Ollama is actively running in your system tray!
- *Browser opens but nothing happens?:* Sometimes LinkedIn popups block the crawler window. Because Playwright launches non-headless, you can manually intervene / click "accept cookies" and the crawler will resume gracefully.

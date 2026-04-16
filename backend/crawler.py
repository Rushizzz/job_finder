import asyncio
import os
import urllib.parse
from playwright.async_api import async_playwright
import ollama
import json

_playwright_context = None

async def stop_spider():
    global _playwright_context
    if _playwright_context:
        try:
            await _playwright_context.close()
        except:
            pass
        _playwright_context = None

async def parse_with_llm(text, target_experience, target_language):
    prompt = f"""
    You are an AI that extracts the PRIMARY job posting from a webpage. 
    CRITICAL INSTRUCTIONS: 
    1. Focus ONLY on the main job described. The 'PAGE TITLE' and 'PAGE H1' inputs below contain the exact Job Title and Company.
    2. IGNORE any 'Similar Jobs', 'Recommended Roles', or sidebar job lists completely.
    3. Evaluate if the PRIMARY job suits someone with '{target_experience}' in '{target_language}'. If the PRIMARY job explicitly demands much higher experience (e.g., 5+ years for a junior), return {{"is_job": false}}. DO NOT swap to a secondary job to compensate!
    4. Extract the Title and Company of the PRIMARY job only.
    Return ONLY a valid JSON object with `is_job` (boolean), `title` (string), `company` (string).
    """
    try:
        response = ollama.chat(model='ministral-3:8b', messages=[
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': text[:4000]}
        ], format='json', options={'temperature': 0})
        
        content = response['message']['content']
        return json.loads(content)
    except Exception as e:
        print(f"Ollama error: {e}")
        return {"is_job": False}

async def run_spider(location, language, experience, crawler_status, db_path):
    global _playwright_context
    
    crawler_status["message"] = "Starting Chrome profile..."
    user_data_dir = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data', 'JobFinderScraper')
    
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=False,
                args=['--disable-blink-features=AutomationControlled']
            )
            _playwright_context = browser
            page = await browser.new_page()
            
            search_term = f"{language} {experience} developer jobs in {location} site:linkedin.com/jobs OR site:indeed.com"
            page_num = 0
            
            while crawler_status["running"]:
                url = f"https://www.google.com/search?q={urllib.parse.quote(search_term)}&start={page_num * 10}"
                
                crawler_status["message"] = f"Searching Google Page {page_num + 1}..."
                await page.goto(url)
                await asyncio.sleep(2)
                
                links_elem = await page.locator("a[href^='http']").all()
                links = []
                for el in links_elem:
                    href = await el.get_attribute("href")
                    if href and ("google.com" not in href) and ("linkedin.com/jobs" in href or "indeed.com" in href):
                        links.append(href)
                
                links = list(set(links))
                if not links:
                    crawler_status["message"] = "No more results found. Waiting before retry..."
                    await asyncio.sleep(10)
                    page_num = 0
                    continue

                crawler_status["message"] = f"Found {len(links)} links on Page {page_num + 1}. Analyzing..."
                
                for link in links:
                    if not crawler_status["running"]:
                        break
                    
                    if os.path.exists(db_path):
                        with open(db_path, "r", encoding='utf-8') as f:
                            db = json.load(f)
                    else:
                        db = {"jobs": []}
                    
                    parsed = urllib.parse.urlsplit(link)
                    if any(urllib.parse.urlsplit(j.get("link", "")).path == parsed.path and urllib.parse.urlsplit(j.get("link", "")).netloc == parsed.netloc for j in db["jobs"]):
                        continue
                    
                    crawler_status["message"] = f"Analyzing: {link[:60]}..."
                    try:
                        await page.goto(link, timeout=15000)
                        page_title = await page.title()
                        page_h1s = await page.evaluate("Array.from(document.querySelectorAll('h1')).map(el => el.innerText).join(' | ')")
                        text_content = await page.evaluate("document.body.innerText")
                        
                        prompt_text = f"PAGE TITLE: {page_title}\nPAGE H1: {page_h1s}\n\nPAGE CONTENT (TRUNCATED):\n{text_content[:5000]}"
                        llm_result = await parse_with_llm(prompt_text, experience, language)
                        if llm_result.get("is_job"):
                            new_job = {
                                "title": llm_result.get("title", "Unknown"),
                                "company": llm_result.get("company", "Unknown"),
                                "link": link,
                                "applied": False,
                                "status": "active"
                            }
                            db["jobs"].append(new_job)
                            with open(db_path, "w", encoding='utf-8') as f:
                                json.dump(db, f, indent=2)
                    except Exception as e:
                        print(f"Error visiting {link}: {e}")
                
                page_num += 1

            crawler_status["message"] = "Search session stopped via UI."
            await browser.close()
            _playwright_context = None

    except Exception as e:
        crawler_status["running"] = False
        crawler_status["message"] = f"Error: {e}"

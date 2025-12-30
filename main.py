#reddit scrapper

#all our imports 
import requests
import json
import csv
import time
from bs4 import BeautifulSoup

#Function Main scraper to get content from redit

def scrape_reddit() -> list[dict]:
    subredddits=[
        "https://www.reddit.com/r/Python",
        "https://www.reddit.com/r/Programming",
        "https://www.reddit.com/r/learnprogramming",
        "https://www.reddit.com/r/coding",
        "https://www.reddit.com/r/programminglanguage"
    ]
    all_data=[]
    for url in subredddits:
        header={
            "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",

        }
        subreddit_name=url.split("/")[-1]
        print(f"Scrapping for : {subreddit_name}")
        try:
            response=requests.get(url,headers=header, timeout=10)
            response.raise_for_status()
            soup=BeautifulSoup(response.content,"html.parser")
            subredddit_data={
                "subreddit_name": subreddit_name.replace("/", ""),
                "url": url,
                "title": soup.title.string if soup.title else None,
                "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            topics=[]
            for heading in soup.find_all(["h1", "h2", "h3", "h4", "h5"]):
                text=heading.get_text(strip=True)
                if text and len(text) > 3:
                    if any(keyword in text.lower() for keyword in ["python", "programming", "code", "developer","coding"]):
                        topics.append({
                            "title": text,
                            "type": "python_topic",
                        })
            discussions=[]
            seen_url=set()
            for link in soup.find_all("a", href=True):
                text=link.get_text(strip=True)
                href=link["href"]
                if text and len(text) > 1 and "/comments/" in href and href not in seen_url:
                    seen_url.add(href)
                    discussions.append({
                        "title": text[:100] +"..." if len(text) > 100 else text, # Added 'text' as the value for the 'title' key
                        "url": href,
                        "type": "discussion"

                    })
            subredddit_data["python_topics"]=topics
            subredddit_data["discussions"]=discussions
            all_data.append(subredddit_data)
            time.sleep(2) # Be respectful of the server
        except Exception as e:
            print(f"Error {e}")
    return all_data

#function -> save sccraped data(Both json and csv)
def save_data(data, filename_json="python_topics.json", filename_csv="python_topics.csv"):
    if not data:
        print("No data to save")
        return 
    try:
        with open(filename_json, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=True)
        print(f"Data saved to {filename_json}")
    except Exception as e:
        print(f"Error saving to JSON: {e}")
    try:
        # Prepare data for CSV
        csv_data = []
        for subreddit in data:
            for topic in subreddit.get("python_topics", []):
                csv_data.append({"subreddit": subreddit["subreddit_name"], "type": "topic", "title": topic["title"], "url": ""})
            for discussion in subreddit.get("discussions", []):
                csv_data.append({"subreddit": subreddit["subreddit_name"], "type": "discussion", "title": discussion["title"], "url": discussion["url"]})

        if csv_data:
            with open(filename_csv, "w", newline="", encoding="utf-8") as file:
                fieldnames = ["subreddit", "type", "title", "url"]
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(csv_data)
            print(f"Data saved to {filename_csv}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")
        
def main():
    data=scrape_reddit()
    if data:
        print("Procccessing data..")
        total_topics=0
        total_discussions=0
        for subreddit in data:
            total_topics+=len(subreddit.get("python_topics",[]))
            total_discussions+=len(subreddit.get("discussions",[]))
        print(f"Total topics: {total_topics}")
        print(f"Total discussions: {total_discussions}")
        save_data(data)
    else:
        print("No data scraped.")
if __name__ == "__main__":
    main()
from playwright.sync_api import sync_playwright
import json
import re

# defining the function to scrape the entertainment news
def scrape_entertainment(page):
    # going to the entertainment page
    page.goto("https://ekantipur.com/entertainment", wait_until="domcontentloaded")
    page.wait_for_timeout(3000) # waiting for the page to load

    # Scroll to trigger lazy image loading
    page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
    page.wait_for_timeout(1500)

    cards = page.query_selector_all("div.category")
    print(f"[Entertainment] Found {len(cards)} cards")

    news_list = []
    for card in cards[:5]:
        try:
            title_el = card.query_selector("h2 a") or card.query_selector("h2")
            title = title_el.text_content().strip() if title_el else None

            img_el = card.query_selector("div.category-image img")
            image_url = None
            if img_el:
                image_url = (
                    img_el.get_attribute("data-src")
                    or img_el.get_attribute("src")
                )

            cat_el = card.query_selector("div.category-name a") or card.query_selector("div.category-name")
            category = cat_el.text_content().strip() if cat_el else "मनोरञ्जन"

            author_el = card.query_selector("div.author-name")
            author = author_el.text_content().strip() if author_el else None
            if author == "":
                author = None

            if title:
                news_list.append({
                    "title": title,
                    "image_url": image_url,
                    "category": category,
                    "author": author,
                })

        except Exception as e:
            print(f"[Entertainment] Item error: {e}")

    return news_list


def scrape_cartoon(page):
    # going to the cartoon page
    
    page.goto("https://ekantipur.com/cartoon", wait_until="domcontentloaded")
    page.wait_for_timeout(3000) # waiting for the page to load
    page.evaluate("window.scrollTo(0, 300)") # scrolling to the bottom of the page
    page.wait_for_timeout(1000) # waiting for the page to load

    card = page.query_selector("div.cartoon-wrapper")
    if not card:
        print("[Cartoon] No div.cartoon-wrapper found.")
        return None

    try:
        img_el = card.query_selector("div.cartoon-image img")
        image_url = None
        if img_el:
            image_url = (
                img_el.get_attribute("data-src")
                or img_el.get_attribute("src")
            )

        desc_el = card.query_selector("div.cartoon-description")

        # extracting the title from the full text
        title_el = desc_el.query_selector("a") if desc_el else None
        title = title_el.text_content().strip() if title_el else None

        # extracting the author name from the full text
        author = None
        if desc_el:
            full_text = desc_el.text_content().strip()

            # Remove the title part
            if title:
                full_text = full_text.replace(title, "", 1)

            # Remove the date from author name
            date_el = desc_el.query_selector("div.date")
            if date_el:
                date_text = date_el.text_content().strip()
                full_text = full_text.replace(date_text, "", 1)

            # for getting the author name from the full text
            author = re.sub(r'^[\s\-–—,]+|[\s\-–—,]+$', '', full_text).strip()
            if not author:
                author = None

        return {
            "title": title,
            "image_url": image_url,
            "author": author,
        }

    except Exception as e:
        print(f"[Cartoon] Error: {e}")
        return None


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) # launching the browser
        # creating a new context
        context = browser.new_context(
            # defining the user agent
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            locale="ne-NP", # defining the locale
        )
        page = context.new_page()

        print("── Entertainment ───────────────────────────────")
        entertainment_news = scrape_entertainment(page)
        print(f"Extracted {len(entertainment_news)} articles.")
        for i, a in enumerate(entertainment_news, 1):
            print(f"  {i}. {a['title']}")

        print("\n── Cartoon of the Day ──────────────────────────")
        cartoon_data = scrape_cartoon(page)
        print(f"  Title:  {cartoon_data.get('title') if cartoon_data else None}")
        print(f"  Author: {cartoon_data.get('author') if cartoon_data else None}")

        output = {
            "entertainment_news": entertainment_news,
            "cartoon_of_the_day": cartoon_data,
        }

        with open("output.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2) # saving the output to a json file and ensure the ascii characters are not escaped

        print("\n✓ Saved output.json")
        browser.close()


if __name__ == "__main__":
    main()
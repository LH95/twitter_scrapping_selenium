from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import quote
from langdetect import detect
from datetime import datetime, timedelta
import time
import pandas as pd
import random
# ========== 查詢參數 ==========
query_base = "(Stocks OR Bonds OR Funds OR Investment) min_replies:100 min_faves:100 min_retweets:100"

# ========== 固定時間範圍 ==========
start_date = "2025-08-06"
end_date = "2025-08-10"

# 切分日期區間 (每天一份，避免被擋)
def split_dates(start, end):
    dates = []
    current = datetime.strptime(start, "%Y-%m-%d")
    end = datetime.strptime(end, "%Y-%m-%d")
    while current <= end:
        next_day = current + timedelta(days=1)
        dates.append((current.strftime("%Y-%m-%d"), next_day.strftime("%Y-%m-%d")))
        current = next_day
    return dates

date_ranges = split_dates(start_date, end_date)

# ========== Setup Chrome ==========
options = webdriver.ChromeOptions()
# options.add_argument('--headless')  # 若不需要視覺化瀏覽器，開啟這行
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ========== 手動登入 ==========
print("🌐 請登入 Twitter，登入完成後按 ENTER...")
driver.get("https://twitter.com/login")
input("✅ 如果您已經登入，請按 ENTER 鍵： ")

# ========== Function: 等待新推文 ==========
def wait_for_new_tweets(driver, seen_count, timeout=15):
    """等待新推文載入，直到數量有變化或超時"""
    start = time.time()
    while time.time() - start < timeout:
        tweets = driver.find_elements(By.XPATH, '//article[@role="article"]')
        if len(tweets) > seen_count:
            return len(tweets)
        time.sleep(1)
    return seen_count

# ========== Scraping ==========
all_data = []
last_seen_id = None  # 可用於增量爬取

for since, until in date_ranges:
    query = f"{query_base} until:{until} since:{since}"
    if last_seen_id:
        query += f" since_id:{last_seen_id}"  # 增量爬取
    search_url = f"https://twitter.com/search?q={quote(query)}&src=typed_query&f=live"

    print(f"\n🔍 抓取區間: {since} ~ {until}")
    driver.get(search_url)
    time.sleep(random.uniform(8, 10))

    seen_urls = set()
    stable_scroll = 0
    last_seen = 0

    for i in range(100):  # 滾動次數
        tweets = driver.find_elements(By.XPATH, '//article[@role="article"]')
        print(f"📄 Scroll {i+1} | 螢幕上大約有幾篇: {len(tweets)} | 共存了多少篇: {len(seen_urls)}")

        # 動態等待
        current_count = wait_for_new_tweets(driver, len(tweets))
        if current_count == len(tweets):  # 沒有增加
            stable_scroll += 1
        else:
            stable_scroll = 0

        if stable_scroll >= 3:
            print("⚠️ 沒有新推文，停止滾動")
            break

        for tweet in tweets:
            try:
                time_elements = tweet.find_elements(By.XPATH, './/time')
                if not time_elements:
                    continue

                time_posted = time_elements[0].get_attribute("datetime")
                tweet_url = time_elements[0].find_element(By.XPATH, './parent::a').get_attribute("href")
                created_at = datetime.fromisoformat(time_posted.replace("Z", "+00:00"))

                id_str = tweet_url.split("/")[-1]

                try:
                    full_text = tweet.find_element(By.XPATH, './/div[@data-testid="tweetText"]').text.strip()
                except:
                    full_text = ''

                try:
                    username = tweet.find_element(By.XPATH, './/div[@data-testid="User-Name"]//span[contains(text(), "@")]').text
                except:
                    username = ''

                try:
                    lang = detect(full_text)
                except:
                    lang = 'und'

                def parse_number(text):
                    text = text.strip()
                    if 'K' in text:
                        return int(float(text.replace('K', '').replace(',', '.')) * 1000)
                    elif 'M' in text:
                        return int(float(text.replace('M', '').replace(',', '.')) * 1000000)
                    try:
                        return int(text.replace(',', ''))
                    except:
                        return 0

                reply = retweet = like = view = 0
                try:
                    lines = tweet.text.splitlines()
                    numbers = lines[-4:]
                    numbers = [parse_number(n) for n in numbers if n.strip() and any(c.isdigit() for c in n)]
                    if len(numbers) == 4:
                        reply, retweet, like, view = numbers
                    elif len(numbers) == 3:
                        reply, retweet, like = numbers
                    elif len(numbers) == 2:
                        reply, retweet = numbers
                    elif len(numbers) == 1:
                        reply = numbers[0]
                except:
                    pass

                try:
                    image_url = tweet.find_element(By.XPATH, './/img[contains(@src,"pbs.twimg.com/media")]').get_attribute("src")
                except:
                    image_url = ''

                if tweet_url not in seen_urls:
                    seen_urls.add(tweet_url)
                    all_data.append({
                        'id_str': id_str,
                        'created_at': created_at.strftime('%Y-%m-%d %H:%M:%S'),
                        'full_text': full_text,
                        'favorite_count': like,
                        'retweet_count': retweet,
                        'reply_count': reply,
                        'view_count': view,
                        'image_url': image_url,
                        'tweet_url': tweet_url,
                        'username': username,
                        'lang': lang
                    })
                    last_seen_id = id_str  # 更新最後 tweet ID
            except Exception as e:
                print("❌ Error parsing tweet:", e)
                continue

        # 雙向滾動：避免推文消失
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(3, 6))
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(random.uniform(2, 4))
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(3, 6))

driver.quit()

# ========== 存成 CSV ==========
df = pd.DataFrame(all_data)
filename = f'tweet_result_{start_date}_to_{end_date}.csv'
df.to_csv(filename, index=False, encoding='utf-8-sig')
print(f"\n✅ 完成！資料存成: {filename}")

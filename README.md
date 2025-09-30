# 🕊 Twitter Scraper using Selenium

This project provides a **Python-based scraper** that extracts tweets from Twitter using **Selenium WebDriver**, without relying on the Twitter API. It supports **manual login**, **keyword and date-based search**, and exports structured data to **CSV**.

---

## ✨ Features

- 🔐 **No Twitter API required** — log in manually via browser.
- 📅 **Date range filtering** — scrape tweets for each day in a given period.
- 🔎 **Advanced search query** — supports Twitter’s advanced search syntax.
- 📊 Extracts:
  - `id_str` — Tweet ID
  - `created_at` — Timestamp
  - `full_text` — Tweet content
  - `username` — Author handle
  - `lang` — Detected language (`langdetect`)
  - `reply_count`, `retweet_count`, `favorite_count`, `view_count`
  - `image_url` — If the tweet contains an image
  - `tweet_url` — Tweet permalink
- 📁 **Export to CSV** — saves clean, structured results.

---

## ⚙️ Requirements

Ensure you have **Python 3.7+** and **Google Chrome** installed.

Install dependencies:

```python
pip install selenium webdriver-manager langdetect pandas
```

---

## 🚀 How to Use

1. Edit search parameters in the script before running:

   ```python
   query_base = "(Stocks OR Bonds OR Funds OR Investment) min_replies:100 min_faves:100 min_retweets:100"
   start_date = "2025-08-06"
   end_date   = "2025-08-10"
   ```

2. Run the script:

   ```python
   python Twitter_Selenium.py
   ```

3. Manual login:

   - The script will open Chrome automatically.
   - Log in to Twitter manually in the browser.
   - After login, press **ENTER** in the terminal to continue.

4. The script will begin scraping tweets and save the result to a CSV file named:

   ```plaintext
   tweet_result_YYYY-MM-DD_to_YYYY-MM-DD.csv
   ```

---

## 📌 Notes

- This script avoids the Twitter API and is meant for educational or research purposes.
- Scraping large amounts of data may violate Twitter’s terms of service. Use responsibly.
- The script supports incremental scraping using last_seen_id to avoid duplicates.



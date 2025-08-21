import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from difflib import unified_diff
import sys

def get_raw_html(url: str) -> str:
    """Fetch the raw HTML (view-source) without JS."""
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()
    return response.text

def get_js_html(url: str) -> str:
    """Fetch JS-rendered HTML using Selenium (headless Chrome)."""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.get(url)
    rendered_html = driver.page_source
    driver.quit()
    return rendered_html

def compare_html(raw_html: str, js_html: str, url: str):
    """Create a unified diff between raw and JS-rendered HTML."""
    diff = unified_diff(
        raw_html.splitlines(),
        js_html.splitlines(),
        fromfile="Raw_HTML",
        tofile="JS_Rendered_HTML",
        lineterm=""
    )
    diff_output = "\n".join(diff)

    filename = f"diff_report_{url.replace('https://','').replace('http://','').replace('/','_')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(diff_output)

    print(f"✅ Diff report saved to {filename}")
    return diff_output


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python crawler_diff.py <URL>")
        sys.exit(1)

    url = sys.argv[1]
    print(f"🔍 Analyzing: {url}\n")

    raw_html = get_raw_html(url)
    js_html = get_js_html(url)

    diff_result = compare_html(raw_html, js_html, url)

    # Show first 50 lines of diff preview
    print("\n--- Diff Preview (first 50 lines) ---\n")
    print("\n".join(diff_result.splitlines()[:50]))

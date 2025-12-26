from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.options import Options
import time

def add_low_stock_to_cart(items: list):
    """
    Logs into Amazon and adds items to the cart.
    This is a demonstration script and selectors may need updating.
    """
    if not items:
        print("No items to reproduce.")
        return

    # Setup Headless Chrome
    chrome_options = Options()
    # chrome_options.add_argument("--headless") # Comment out to see it happen
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)

    try:
        driver.get("https://www.amazon.com")
        
        # NOTE: Login flow is complex and often blocked by CAPTCHA/OTP.
        # This is a simplified example of searching and adding to cart
        # assuming the user handles login or uses a session with cookies.
        
        for item in items:
            search_term = f"{item.get('brand')} {item.get('name')}"
            print(f"Searching for: {search_term}")
            
            search_box = driver.find_element(By.ID, "twotabsearchtextbox")
            search_box.clear()
            search_box.send_keys(search_term)
            search_box.send_keys(Keys.RETURN)
            
            time.sleep(2)
            
            # Click the first result's "Add to Cart" if available
            # This is highly dependent on Amazon's DOM structure
            try:
                # Naive selector for the first result
                results = driver.find_elements(By.CSS_SELECTOR, "div.s-result-item")
                if results:
                    first_result = results[0]
                    first_result.click()
                    time.sleep(2)
                    
                    add_to_cart_btn = driver.find_element(By.ID, "add-to-cart-button")
                    add_to_cart_btn.click()
                    print(f"Added {search_term} to cart")
                    time.sleep(2)
            except Exception as e:
                print(f"Failed to add {search_term}: {e}")

    except Exception as e:
        print(f"Selenium Error: {e}")
    finally:
        driver.quit()

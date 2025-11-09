from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager 
from datetime import datetime
import random
import time
import re


class Scraper:
    """Scrapes product information from e-commerce websites."""
    
    def __init__(self, headless=True, proxies=None):
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        ]

        self.chrome_options = Options()
        if headless:
            self.chrome_options.add_argument("--headless=new")
        self.chrome_options.add_argument("--disable-gpu")
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument(f"user-agent={random.choice(self.user_agents)}")
        self.chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        self.chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.chrome_options.add_experimental_option("useAutomationExtension", False)
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=self.chrome_options
        )
        self.wait = WebDriverWait(self.driver, 10)

    def random_delay(self, min_seconds=2, max_seconds=5):
        """Add random delay to mimic human behavior."""
        time.sleep(random.uniform(min_seconds, max_seconds))

    def get_data(self, url):
        """
        Extract product data from URL.
        
        Args:
            url (str): Product URL to scrape
            
        Returns:
            dict: Product information (name, price, currency, date) or None if failed
        """
        url = url.strip()                         
        if url.startswith("url="):
            url = url.split("url=", 1)[1]     
        try:
            print(f"🌐 Loading page")
            self.driver.get(url)
            self.random_delay(2, 4)

            product_name = None
            print("\nExtracting product title...")
            
            title_selectors = [
                (By.ID, "productTitle"),
                (By.CSS_SELECTOR, "#productTitle"),
                (By.XPATH, "//span[@id='productTitle']"),
            ]
            
            for by, selector in title_selectors:
                try:
                    title_element = self.wait.until(EC.presence_of_element_located((by, selector)))
                    product_name = title_element.text.strip()
                    if product_name:
                        print(f"✓ Product: {product_name[:50]}...")
                        break
                except (TimeoutException, NoSuchElementException):
                    continue
            
            if not product_name:
                raise ValueError("Could not find product title")
            
            time.sleep(random.uniform(0.5, 1.5))
            
            # Extract price with multiple strategies
            print("Extracting price...")
            price = None
            currency = None
            
            # Strategy 1: a-offscreen (hidden price element)
            price_selectors = [
                "span.a-price span.a-offscreen",
                ".a-price .a-offscreen",
                "span.a-offscreen",
                "#corePriceDisplay_desktop_feature_div span.a-offscreen",
                "#corePrice_desktop span.a-offscreen"
            ]
            
            for selector in price_selectors:
                try:
                    price_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    price_text = price_elem.get_attribute('textContent').strip()
                    
                    if price_text:
                        print(f"Found price text: {price_text}")
                        
                        # Extract currency and price
                        if '€' in price_text:
                            currency = '€'
                            price = price_text.replace('€', '').replace(',', '.').replace(' ', '').strip()
                        elif '$' in price_text:
                            currency = '$'
                            price = price_text.replace('$', '').replace(',', '').strip()
                        elif '£' in price_text:
                            currency = '£'
                            price = price_text.replace('£', '').replace(',', '.').strip()
                        else:
                            currency = '€'
                            price = price_text.replace(',', '.').replace(' ', '').strip()
                        
                        # Validate price
                        try:
                            float(price.replace(',', '.'))
                            print(f"✓ Price: {currency}{price}")
                            break
                        except ValueError:
                            price = None
                            continue
                            
                except (NoSuchElementException, Exception) as e:
                    continue
            
            # Strategy 2: Whole + Fraction
            if not price:
                print("Trying whole+fraction method...")
                try:
                    whole_elem = self.driver.find_element(By.CLASS_NAME, "a-price-whole")
                    fraction_elem = self.driver.find_element(By.CLASS_NAME, "a-price-fraction")
                    
                    whole = whole_elem.text.strip().replace('.', '').replace(',', '').rstrip('.,')
                    fraction = fraction_elem.text.strip()
                    price = f"{whole}.{fraction}"
                    
                    try:
                        currency_elem = self.driver.find_element(By.CLASS_NAME, "a-price-symbol")
                        currency = currency_elem.text.strip()
                    except:
                        currency = '€'
                    
                    print(f"✓ Price (whole+fraction): {currency}{price}")
                
                except Exception as e2:
                    print(f"Whole+fraction failed: {str(e2)[:50]}")
            
            # Strategy 3: Look for any price-like pattern on the page
            if not price:
                print("Trying pattern matching on visible price elements...")
                try:
                    price_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                        "span.a-price, .a-price, #corePrice_feature_div, #corePriceDisplay_desktop_feature_div")
                    
                    for elem in price_elements:
                        text = elem.text.strip()
                        if text and any(symbol in text for symbol in ['€', '$', '£']):
                            print(f"Found price-like element: {text}")
                            
                            for symbol in ['€', '$', '£']:
                                if symbol in text:
                                    currency = symbol
                                    # Extract just the number part
                                    match = re.search(r'[\d\s.,]+', text)
                                    if match:
                                        price = match.group().replace(',', '.').replace(' ', '').strip()
                                        try:
                                            float(price.replace(',', '.'))
                                            print(f"✓ Price (pattern): {currency}{price}")
                                            break
                                        except ValueError:
                                            continue
                            if price:
                                break
                except Exception as e3:
                    print(f"Pattern matching failed: {str(e3)[:50]}")
            
            if not price:
                print("\n⚠️ All price extraction methods failed")
                # Print page source snippet for debugging
                try:
                    page_text = self.driver.find_element(By.TAG_NAME, "body").text[:500]
                    print(f"Page snippet: {page_text}")
                except:
                    pass
                raise ValueError("Failed to extract price")
            
            # Get current date
            current_date = datetime.now().strftime("%d/%m/%Y")
            
            # Build result
            result = {
                'product_name': product_name,
                'price': price,
                'currency': currency,
                'date': current_date
            }
            
            return result
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            
            # Save screenshot
            try:
                screenshot_path = f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"📸 Screenshot saved: {screenshot_path}")
            except:
                pass
            
            return None

    def close(self):
        """Close browser session."""
        self.driver.quit()
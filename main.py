from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time

def click_toggle(driver, xpath, timeout):
    try:
        button = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        button.click()
        print(f"Clicked button with xpath: {xpath}")
        return True
    except Exception as e:
        print(f"Could not find or click button with xpath {xpath}: {e}")
        return False

def is_site_available(driver, timeout=2):
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'list-entry')]"))
        )
        print("Site available!")
        return True
    except Exception:
        return False

def create_chrome_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    driver_instance = webdriver.Chrome(options=options)
    return driver_instance

def select_link(use_new):
    #link_real is actual campsite, link_test is just to test if it'll book it
    # Change dates for link_test and run it to ensure it books the site
    link_real = "https://reservations.ontarioparks.ca/create-booking/results?resourceLocationId=-2147483600&mapId=-2147483428&searchTabGroupId=0&bookingCategoryId=0&startDate=2025-08-24&endDate=2025-08-29&nights=5&isReserving=true&equipmentId=-32768&subEquipmentId=-32768&peopleCapacityCategoryCounts=%5B%5B-32768,null,1,null%5D%5D&searchTime=2025-08-10T13:38:58.421&flexibleSearch=%5Bfalse,false,%222025-07-01%22,1%5D&filterData=%7B%22-32736%22:%22%5B%5B1%5D,0,0,0%5D%22,%22-32726%22:%22%5B%5B1%5D,0,0,0%5D%22%7D"
    link_test = "https://reservations.ontarioparks.ca/create-booking/results?resourceLocationId=-2147483600&mapId=-2147483428&searchTabGroupId=0&bookingCategoryId=0&startDate=2025-09-04&endDate=2025-09-05&nights=1&isReserving=true&equipmentId=-32768&subEquipmentId=-32768&peopleCapacityCategoryCounts=%5B%5B-32768,null,1,null%5D%5D&searchTime=2025-08-10T13:39:24.273&flexibleSearch=%5Bfalse,false,%222025-07-01%22,1%5D&filterData=%7B%22-32736%22:%22%5B%5B1%5D,0,0,0%5D%22,%22-32726%22:%22%5B%5B1%5D,0,0,0%5D%22%7D"
    selected_link = link_test if use_new else link_real
    return selected_link

def wait_and_click(driver, xpath, timeout):
    return click_toggle(driver, xpath, timeout)

def find_reserve_button(driver, timeout=3):
    xpath = "//span[contains(@class, 'mdc-button__label') and text()=' Reserve ']"
    try:
        reserve_btn = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.XPATH, xpath))
        )
        return reserve_btn
    except TimeoutException:
        return None

def main():
    print("started")

    # Run_Test will run a test link that will book a campsite
    run_test = False
    run_automation = True

    driver = None
    try:
        driver = create_chrome_driver()
        url_to_open = select_link(run_test)
        driver.get(url_to_open)

        if run_automation:
            wait_and_click(driver, "//div[contains(@class, 'btn-search-results-toggle-label') and text()=' List ']", 20)

            while True:
                site_found = is_site_available(driver, timeout=5)
                if site_found:
                    print("Site found! Stopping automation.")
                    break
                time.sleep(5)

                clicked_map = wait_and_click(driver, "//div[contains(@class, 'btn-search-results-toggle-label') and text()=' Map ']", 20)
                if not clicked_map:
                    print("Failed to switch to Map view.")
                time.sleep(1)

                clicked_list = wait_and_click(driver, "//div[contains(@class, 'btn-search-results-toggle-label') and text()=' List ']", 20)
                if not clicked_list:
                    print("Failed to switch back to List view.")

            print("Found Campsite!")

            while True:
                reserve_btn = find_reserve_button(driver, timeout=3)
                if reserve_btn is not None:
                    break
                else:
                    clicked_campsite = wait_and_click(driver, "//div[contains(@class, 'list-entry')]", 3)
                    if clicked_campsite:
                        time.sleep(1)
                    else:
                        print("Failed to click campsite.")
                        break

            wait_and_click(driver, "//span[contains(@class, 'mdc-button__label') and text()=' Reserve ']", 3)
            wait_and_click(driver, "//div[contains(@class, 'button-contents') and text()=' Acknowledge ']", 3)

            print("Clicked Reserve and Acknowledge. Switching to manual control.")
            input("Manual control: Press Enter to close the browser...")

        else:
            input("Automation paused. Press Enter to close the browser...")

    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    main()
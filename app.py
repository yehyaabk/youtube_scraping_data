from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys
import time  
from selenium.webdriver.remote.webelement import WebElement
from tabulate import tabulate


channel = input("What Channel Are You Looking For?: ")

options = webdriver.ChromeOptions()
options.add_experimental_option("detach", True)
# options.add_argument("--headless=new")

def remove_cookies(driver: WebDriver):
    try :
        reject_button = driver.find_element(By.CSS_SELECTOR, 'button[aria-label="Reject all"]')
        reject_button.click()
        print("Cookie Banner Deleted")
    except NoSuchElementException:
        print("No Cookie Banner")

def find_videos_containers(driver: WebDriver):
    try:
        container = driver.find_element(By.ID, "contents")
        videos_container = container.find_elements(By.XPATH, "./*")
        return videos_container
    except NoSuchElementException:
        print("Videos Container Not Found !")
        return None


        
def extract_video_information(videos_container: List[WebElement]) -> List[Dict[str, Any]]:
    videos_info = []
    
    for video in videos_container:
        try:
            first_metadata_div = video.find_element(By.CSS_SELECTOR, 'div[class="ytLockupMetadataViewModelTextContainer"]')
            second_metadata_div = video.find_element(By.CSS_SELECTOR, 'div[class="ytContentMetadataViewModelMetadataRow"]')

            video_title = first_metadata_div.find_element(By.TAG_NAME, "h3").get_attribute("title")
            video_link = first_metadata_div.find_element(By.TAG_NAME, "a").get_property("href")
            video_views = second_metadata_div.find_element(By.XPATH, "./span[1]").text
            video_date_of_publish = second_metadata_div.find_element(By.XPATH, "./span[3]").text

            video_info = {
                "title": video_title,
                "link": video_link,
                "views": video_views,
                "date": video_date_of_publish,
            }

            videos_info.append(video_info)
        except NoSuchElementException:
            print("Skipping a video :  missing expected element")
            continue

    return videos_info

def load_more_videos(driver):
    for _ in range(10):
        page = driver.find_element(By.TAG_NAME, "html")  
        page.send_keys(Keys.PAGE_DOWN)
        time.sleep(1)


with webdriver.Chrome(options=options) as driver:
    url= f"https://www.youtube.com/@{channel}/videos"
    driver.get(url)
    driver.maximize_window()
    remove_cookies(driver)
    load_more_videos(driver)
    videos_containers = find_videos_containers(driver=driver)
    videos_info = extract_video_information(videos_containers)
    # print(tabulate(videos_info, headers="keys" ,tablefmt="fancy_grid"))   

    with open('./output.txt', "w",encoding="utf-8") as file:
        file.write(tabulate(videos_info, headers="keys" ,tablefmt="fancy_grid"))








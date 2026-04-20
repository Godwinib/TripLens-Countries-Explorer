import requests
from .config import urls
from requests.exceptions import RequestException, HTTPError
import time

def api_connect():
    # Initialize as a list since you want to append multiple items
    complete_data = []
    
    try:
        response = requests.get(urls['url_1'])
        response.raise_for_status()
        data_1 = response.json()
        
        # Wait for 2 seconds before making the next request
        time.sleep(2)
        
        response = requests.get(urls['url_2'])
        response.raise_for_status()
        data_2 = response.json()
        
        # Merge the two datasets based on the country name
        # Assuming both APIs return data in the same order (by country)
        # and have matching country objects
        for response_1, response_2 in zip(data_1, data_2):
            # Merge the two dictionaries and append to list
            complete_data.append({**response_1, **response_2})
            
        return complete_data
        
    except HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return None
    except RequestException as req_err:
        print(f"Request error occurred: {req_err}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None
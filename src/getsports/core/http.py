import requests
import urllib3

# Remove warning de SSL (só para desenvolvimento)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fetch_html(url: str, timeout: int = 15) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=timeout, verify=False)
    response.raise_for_status()
    return response.text

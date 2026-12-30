import requests

owner = input("Github username: ")
repo = input("Repo name: ")

url = f"https://api.github.com/repos/{owner}/{repo}"

response = requests.get(url, timeout = 10)

if response.status_code == 200:
    data = response.json()
    print("Name:", data["name"])
    print("Language:", data["language"])
    print("Description:", data["description"])
    
else:
    print("Could not get the repo. Error:", response.status_code)
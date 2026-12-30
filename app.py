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
    print("Last updated", data["updated_at"])


    files_response = requests.get(url + "/contents", timeout=10)
    has_readme = False
    has_dependencies = False
    has_tests = False
    if files_response.status_code == 200:
        items = files_response.json()
        for item in items:
            print(item["name"])
            dependency_files = ["requirements.txt", "package.json", "pom.xml"]

            if item["name"].lower() in dependency_files:
                has_dependencies = True
                

            elif item["name"].lower() in ["test", "tests"] and item["type"] == "dir":
                has_tests = True
                

            elif item["name"].lower() == "readme.md":
                has_readme = True


        print("\nReadiness check")
        print("README:", "Yes" if has_readme else "No")
        print("Dependencies:", "Yes" if has_dependencies else "No")
        print("Tests:", "Yes" if has_tests else "No")

        score = 0
        nextSteps = []

        if has_readme:
            score += 40

        else:
            nextSteps.append("Add a README explanation to make your repo better")


        if has_dependencies:
            score += 25
        
        else:
            nextSteps.append("Add dependencies to make your repo better")
        
        if has_tests:
            score += 35
        
        else:
            nextSteps.append("Add a tests folder to check that your code works")

        if nextSteps == []:
            print("Your file is perfect for now")
        else:
            print("A suggestion for you " + nextSteps[0])



        print(f"\nScore: {score}/100")

        commits_response = requests.get(url + "/commits", timeout=10)

        short_count = 0
        
        if commits_response.status_code == 200:
            commits = commits_response.json()
            for c in commits:
                if len(c["commit"]["message"])<10:
                    short_count +=1
            
            print(f"Number of commits this checked: {len(commits)}" )
            print(f"Short messages(under 10 characters): {short_count}")
        
        else:
            print("Could not get commits. Error:", commits_response.status_code)
            
        
        
else:
    print("Could not get the repo. Error:", response.status_code)

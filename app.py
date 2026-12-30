import requests
from dotenv import load_dotenv
from google import genai
import time

load_dotenv(override=True)
client = genai.Client()
def ask_ai(prompt):
    for attempt in range(3):
        try:
            return client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )
        except Exception:
            if attempt == 2:
                raise
            print("AI is busy, trying again...")
            time.sleep(5)

owner = input("Github username: ")
repo = input("Repo name: ")

url = f"https://api.github.com/repos/{owner}/{repo}"

try:
    response = requests.get(url, timeout=10)
except requests.RequestException:
    print("Could not reach GitHub. Check your internet and try again.")
    raise SystemExit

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



        code_text = ""
        files_read = 0
        for item in items:
            if item["type"] == "file" and item["name"].endswith((".py", ".java", ".js")):
                file_response = requests.get(item["download_url"], timeout=10)
    
                if file_response.status_code == 200:
                    code_text += f"\n\nFile: {item['name']}\n{file_response.text[:3000]}"
                    files_read += 1
                    
                if files_read == 3:
                    break
    
                if files_read == 0:
                    print("No code files found in the top folder.")
            
                else:
                    prompt = f"""Ask 3 short interview questions about this code. 
                    Mention the file name in each question. Use simple English. {code_text}"""
        
                    fallback = [
                        "What problem does your project solve?",
                        "Which part was hardest to build, and why?",
                        "What would you improve next?"
                    ]
        
                    try:
                        ai_response = ask_ai(prompt)
                        questions = []
                        for line in ai_response.text.splitlines():
                            if line.strip().endswith("?"):
                                questions.append(line.strip())
                        print("\nQuestions about your code:")
                    except Exception:
                        questions = []
        
                    if len(questions) == 0:
                        questions = fallback
                        print("\nAI questions are unavailable. Sample questions:")
        
                    for question in questions:
                        print("\n" + question)
                        answer = ""
                        while answer == "":
                            answer = input("Your answer: ").strip()
                        score_prompt = f"""Code:
        {code_text}
        
        Question: {question}
        Student's answer: {answer}
        
        Score the answer out of 10. Give one good point and one
        thing to improve, in simple English."""
        
                        try:
                            result = ask_ai(score_prompt)
                            print(result.text)
                        except Exception:
                            print("Could not score this answer right now.")
                    
                
else:
    print("Could not get the repo. Error:", response.status_code)

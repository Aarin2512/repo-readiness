import streamlit as st
import requests
from dotenv import load_dotenv
from google import genai
import time
import os
import json


load_dotenv(override=True)
client = genai.Client()

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]

def ask_ai(prompt):
    last_error = None
    for model in MODELS:
        try:
            return client.models.generate_content(model=model, contents=prompt)
        except Exception as error:
            last_error = error
            time.sleep(2)
    raise last_error


st.title("Repo Readiness")
st.write("Is your repo really ready? Check your score.")

link = st.text_input("Paste your GitHub repo link")

if st.button("Check"):
    st.session_state.pop("brief", None)
    st.session_state.pop("questions", None)
    parts = link.strip().rstrip("/").split("/")

    if "github.com" in link and len(parts) >= 2:
        owner = parts[-2]
        repo = parts[-1]
        url = f"https://api.github.com/repos/{owner}/{repo}"
        
        
        try:
            files_response = requests.get(url + "/contents", timeout=10)
        except requests.RequestException:
            st.error("Could not reach GitHub. Try the saved sample below.")
            files_response = None
        
        
        if files_response is not None and files_response.status_code == 200:
            names = []
            folders = []
            for item in files_response.json():
                names.append(item["name"].lower())
                if item["type"] == "dir":
                    folders.append(item["name"].lower())

            has_readme = "readme.md" in names
            has_dependencies = "requirements.txt" in names or "package.json" in names or "pom.xml" in names
            has_tests = "tests" in folders or "test" in folders

            score = 0
            code_text = ""
            count = 0
            for item in files_response.json():
                if item["type"] == "file" and item["name"].endswith((".py", ".java", ".js")):
                    file_response = requests.get(item["download_url"], timeout=10)
                    if file_response.status_code == 200:
                        code_text += f"\n\nFile: {item['name']}\n{file_response.text[:20000]}"
                        count += 1
                if count == 3:
                    break

            questions = []
            if code_text:
                try:
                    with st.spinner("Writing questions..."):
                        reply = ask_ai("Ask 4 short questions about this code, one per line, "
                                       "mentioning the file name. The 4th must ask how the student "
                                       "would rebuild one part of it in Java. "
                                       "Every question must end with a question mark. "
                                       "No introduction.\n" + code_text)
                    for line in reply.text.splitlines():
                        if line.strip().endswith("?"):
                            questions.append(line.strip())
                except Exception as error:
                    st.caption(f"AI error: {error}")

            if not questions:
                st.warning("AI questions are unavailable. Showing sample questions.")
                questions = ["What problem does your project solve?",
                             "Which part was hardest to build, and why?",
                             "What would you improve next?",
                             "How would you build one part of this project in Java?"]

            for i in range(10):
                st.session_state.pop(f"answer_{i}", None)
                st.session_state.pop(f"result_{i}", None)
            st.session_state["questions"] = questions
            st.session_state["code"] = code_text



            if has_readme:
                score += 40
            if has_dependencies:
                score += 25
            if has_tests:
                score += 35

            if not has_readme:
                next_step = "Add a README explaining your project."
            elif not has_dependencies:
                next_step = "Add a dependency file such as requirements.txt."
            elif not has_tests:
                next_step = "Add a tests folder."
            else:
                next_step = "All basic checks passed."

            commits = []
            commits_response = requests.get(url + "/commits", timeout=10)
            if commits_response.status_code == 200:
                for c in commits_response.json()[:5]:
                    message = c["commit"]["message"].splitlines()[0]
                    commits.append(f"{c['sha'][:7]}: {message}")


            ci_response = requests.get(url + "/contents/.github/workflows", timeout=10)
            has_ci = ci_response.status_code == 200

            readme_note = "No README found"
            for item in files_response.json():
                if item["name"].lower() == "readme.md":
                    text = requests.get(item["download_url"], timeout=10).text.lower()
                    if len(text) > 300 and ("install" in text or "run" in text):
                        readme_note = "Has some detail and mentions how to run or install"
                    else:
                        readme_note = "Needs more detail or setup steps"

            short_count = 0
            if commits_response.status_code == 200:
                for c in commits_response.json():
                    if len(c["commit"]["message"]) < 10:
                        short_count += 1

            st.session_state["brief"] = {
                "score": score,
                "README": has_readme,
                "Dependencies": has_dependencies,
                "Tests": has_tests,
                "next": next_step,
                "files": [item["name"] for item in files_response.json()],
                "commits": commits,
                "ci": has_ci,
                "readme_note": readme_note,
                "short": short_count
            }
        
        
        elif files_response is not None:
            if files_response.status_code == 404:
                st.error("Repo not found. It may be private, empty or misspelled.")
            elif files_response.status_code in [403, 429]:
                st.error("GitHub limit reached. Try later or use the saved sample.")
            else:
                st.error(f"GitHub error: {files_response.status_code}")
    else:
        st.error("Please paste a link like https://github.com/name/project")

if "brief" in st.session_state and st.button("Save as sample"):
    sample = {key: st.session_state.get(key) for key in ["brief", "questions", "code"]}
    with open("sample.json", "w") as f:
        json.dump(sample, f)
        st.success(f"Sample saved to: {os.path.abspath('sample.json')}")

if st.button("Show saved sample"):
    try:
        with open("sample.json") as f:
            st.session_state.update(json.load(f))
        st.info("This is a saved sample, not a live check.")
    except FileNotFoundError:
        st.error("No sample saved yet.")




if "brief" in st.session_state:
    brief = st.session_state["brief"]
    st.metric("Readiness score", f"{brief['score']}/100")
    for name in ["README", "Dependencies", "Tests"]:
        st.write(name, "✅" if brief[name] else "❌")
    st.info(brief["next"])

    
    st.write("CI workflow:", "✅" if brief["ci"] else "❌")
    st.write("README clarity:", brief["readme_note"])
    st.write("Commit messages under 10 characters:", brief["short"])
    
    
    st.subheader("Evidence")
    st.write("Top-level files checked:", ", ".join(brief["files"]))
    st.write("Latest commits:")
    for commit in brief["commits"]:
        st.text(commit)


for i, question in enumerate(st.session_state.get("questions", [])):
    st.write(question)
    answer = st.text_area("Your answer", key=f"answer_{i}")

    if st.button("Score my answer", key=f"score_{i}") and answer.strip():
        try:
            result = ask_ai(f"Code:\n{st.session_state['code']}\n"
                            f"Question: {question}\nAnswer: {answer}\n"
                            "Score out of 10. Give one good point and one thing to improve. "
                            "Do not write an example answer.")
            st.session_state[f"result_{i}"] = result.text
        except Exception:
            st.error("Could not score this right now. Please try again.")

    if f"result_{i}" in st.session_state:
        st.write(st.session_state[f"result_{i}"])

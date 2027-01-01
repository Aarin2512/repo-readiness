import streamlit as st
import requests
from dotenv import load_dotenv
from google import genai
import time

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


st.title("Repo Readiness")
st.write("Is your repo really ready? Check your score.")

link = st.text_input("Paste your GitHub repo link")

if st.button("Check"):
    parts = link.strip().rstrip("/").split("/")

    if "github.com" in link and len(parts) >= 2:
        owner = parts[-2]
        repo = parts[-1]
        url = f"https://api.github.com/repos/{owner}/{repo}"
        files_response = requests.get(url + "/contents", timeout=10)

        if files_response.status_code == 200:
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
                        reply = ask_ai("Ask 3 short questions about this code, one per line, "
                                       "mentioning the file name. No introduction.\n" + code_text)
                    for line in reply.text.splitlines():
                        if line.strip().endswith("?"):
                            questions.append(line.strip())
                except Exception:
                    pass

            if not questions:
                st.warning("AI questions are unavailable. Showing sample questions.")
                questions = ["What problem does your project solve?",
                             "Which part was hardest to build, and why?",
                             "What would you improve next?"]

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

            st.metric("Readiness score", f"{score}/100")
            st.write("README:", "✅" if has_readme else "❌")
            st.write("Dependencies:", "✅" if has_dependencies else "❌")
            st.write("Tests:", "✅" if has_tests else "❌")
        else:
            st.error(f"Could not read the repo. Error: {files_response.status_code}")
    else:
        st.error("Please paste a link like https://github.com/name/project")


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
# Repo Readiness
Is your repo really ready? Paste a public GitHub repo link to get a readiness score, then answer questions about your own code.

Built for SharkHack 2027, problem statement PS-D: Repo Audit & Technical Readiness Brief.

## Features of Repo Readiness
->Checks for a README, a dependency file and a tests folder, and gives a score out of 100

->Suggests one next step

->Shows evidence: top-level files and the latest commits

->Shows CI setup, README clarity and short commit messages

->Asks AI questions about your code, including one about rebuilding it in Java

->Scores your answers out of 10 with feedback

->Falls back to other AI models, sample questions or a saved sample when something fails

## How to run
->Install the tools: python -m pip install -r requirements.txt

->Copy .env.example, name the copy .env, and add your Gemini API key

->Start the app: python -m streamlit run web.py

->Paste a repo link such as https://github.com/name/project and click Check

## Services used
->GitHub API: repo files and commits

->Google Gemini: questions and answer scoring (gemini-3.8-flash, with gemini-3.5-flash-lite and gemini-3.1-flash-lite as backups)

## Score
README score: 40, Tests score: 35, Dependency file score: 25

## Limitations
->Only public repos are supported

->Only files in the top folder are checked (apart from CI workflows)

->The AI reads up to 3 code files (.py, .java, .js)

->README clarity is a rough check based on length and a few words

->AI scores are a guide and can be wrong

->GitHub limits the number of requests made without a token

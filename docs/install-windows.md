# Install on Windows

1. Install Python 3.12 and Ollama from their official websites.

2. Clone the repository:
   git clone https://github.com/Venil-Chand/meeting-notes-ai.git

3. Navigate to the project directory:
   cd meeting-notes-ai

4. Create a virtual environment:
   py -3.12 -m venv .venv

5. Allow scripts for this process:
   Set-ExecutionPolicy -Scope Process

6. Activate the virtual environment:
   .venv\Scripts\Activate.ps1

7. Install pinned requirements:
   python -m pip install -r requirements.txt -c constraints.txt

8. Pull the recommended model Gemma 4:
   ollama pull gemma4:e4b

9. Run the Streamlit app:
   streamlit run app.py

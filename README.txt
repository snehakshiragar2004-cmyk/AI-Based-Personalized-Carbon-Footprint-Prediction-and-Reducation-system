AI-Based Personalized Carbon Footprint Prediction and Reduction System

HOW TO RUN ON WINDOWS

1. Open this folder in VS Code or PyCharm.
2. Open Terminal.
3. Create a virtual environment (optional):
   python -m venv venv
   venv\Scripts\activate

4. Install packages:
   pip install -r requirements.txt

5. Train the ML model:
   python src/train_model.py

6. Start Streamlit:
   streamlit run app.py

7. Open the URL shown by Streamlit, normally:
   http://localhost:8501

NOTE:
The supplied dataset is a small demonstration dataset. For a final-year project,
replace/expand it with a properly sourced carbon-emission dataset and document
the emission assumptions in your report.

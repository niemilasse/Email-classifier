# Email-classifier
This project combines machine learning with local LLMs provided by Ollama to automatically categorise emails, identify emails that require action and generate reply suggestions. All emails are processed locally. The project is a work in progress.
Features:
- Automatic email classification: Categorizes emails using a Scikit-learn machine learning model (TF-IDF character n-gram feature extraction and Logistic Regression).
- AI-powered email analysis: Uses a local LLM from Ollama (qwen3.5:4b as a default) to analyze email content and identify important information.
- Action detection: Identifies emails that require a response or further action.
- Priority detection: Helps identify emails that may need attention.
- Reply suggestions: Generates suggested replies using AI.
- Email storage: Uses SQLite to store emails and analysis results.
- IMAP integration: Fetches emails directly from an email account.
- Human feedback: Allows users to review and correct email classifications. Feedback data can be used to retrain the model for more accurate results.

The classifier currently categorises emails into 7 categories:
- Work
- School
- Finance
- Shopping
- Personal
- Newsletter
- Other
But the user can of course add or delete categories as they please while training their own classifier.

# Technologies
- Python
- Scikit-learn
- Pandas
- Ollama
- SQLite
- Joblib
- IMAP
- Python-dotenv

# Project structure
#Email-classifier/
#│
#├── src/
#│   ├── Emails.py
#│   ├── fetch_emails.py
#│   ├── classifier.py
#│   ├── classifier_training.py
#│   ├── database.py
#│   ├── AI_review.py
#│   ├── verify_classifications.py
#│   └── retrain_from_sql.py
#│   └── emails.csv.example
#├── .env.example
#├── .gitignore
#├── requirements.txt
#└── README.md

# Installation
1. Clone the repository
2. Create a virtual environment
3. Install python dependencies (specified in requirements.txt)
4. Configure your email access
- Replace the .env.example file with .env containing your email credentials
5. Install Ollama
- Download Ollama from: https://ollama.com/download
- Download the model used by the project: 'ollama pull qwen3.5:4b' (alternatively download another model and replace qwen3.5:4b in AI_review.py)
- Make sure Ollama works (try 'ollama run <model>')

# Training the classifier
Initial training requires labeled email examples:
- Rename emails.csv.example to emails.csv and prepare a dataset containing example emails with the columns: title,body,category
- Run classifier_training.py which should save a model as a .joblib file

# Database
- The project uses SQLite to store processed emails and their analysis as well as corrections / verifications.
- The database is created automatically when the database initialization functions run.
- You do not need to create the database manually.

# Running the classifier / assistant
- After training a model, configuring your email and downloading Ollama you can run Emails.py
- The script fetches emails from your inbox and classifies them into categories, Ollama's model is used to determine the priority of the email and to generate a reply suggestion if needed
- After processing recent emails the script prints a summary into the terminal
- Everything is saved into the database

# Retraining the classifier
- The classifier can be retrained using verify_classifications.py and retrain_from_sql.py
- When you have accumulated emails into the database run verify_classifications.py
- You are asked to verify or correct classifications made by the classification model, verifications and corrections are saved into the database
- After the verification process run retrain_from_sql.py
- A new classification model is trained with data from emails.csv and verified emails from your SQL-database. The model is saved as .joblib overwriting the previous model

# Future improvements
The project is still under development. Possible improvements include:
- Improved classification accuracy
    - Classification accuracy largely depends on the amount and variety of training data.
    - In the author's experience, the classifier has achieved over 80% accuracy with approximately 200 training emails (higher accuracy is               certainly possible with more data). However, inboxes with a wider variety of email types may require more training examples to                     achieve similar results.
    - Accuracy may also vary depending on the quality of the labels and how representative the training data is.
- Improved reply suggestions
    - Currently Ollama's reply suggestions, especially in Finnish, are bad. This could be improved with prompt engineering and experimenting with        different models.
- Running the script could automatically sort emails into different folders and create drafts from reply suggestions.
- GUI?

# capstone-project-main


# Environment setup(Windows) - run the commands in this order - To install python 3.15.2 and other relevant libraries that is mentioned in the requirements.txt file.


Download the python-manager-26.4.msix file from the official python.org using link: https://www.python.org/downloads/release/pymanager-264/


Once the python-manager-26.4.msix file is download in your system, run the msix file with administrator privilege to install python 3.15.2


Once successfully installed, open the command prompt and run the following command: python --version to verify the version of python installed.


Create a virtual environment by running the following command: python -m venv myenv


Activate the virtual environment "myenv" in windows by running the following command: myenv\Scripts\activate


python -m pip install --upgrade pip


pip install pandas==3.1.1 numpy==2.5.5 scipy==1.18.1 scikit-learn==1.9.1 imbalanced-learn==0.14.2 duckdb==2.0.1 matplotlib==3.11.2 seaborn==0.13.2 streamlit==1.67.0 requests==2.34.2 pytest==9.2.0

python -c "import pandas, numpy, scipy, sklearn, imblearn, duckdb, matplotlib, seaborn, streamlit, requests, pytest; print('pandas:', pandas.__version__); print('numpy:', numpy.__version__); print('scipy:', scipy.__version__); print('scikit-learn:', sklearn.__version__); print('imbalanced-learn:', imblearn.__version__); print('duckdb:', duckdb.__version__); print('matplotlib:', matplotlib.__version__); print('seaborn:', seaborn.__version__); print('streamlit:', streamlit.__version__); print('requests:', requests.__version__); print('pytest:', pytest.__version__)"

Run the generate_data.py script from the root using the following command **python generate_data.py** and the following data files are generated under data folder:
1. agents.csv
2. guard_tests.csv
3. kb_articles.csv
4. kb_questions.csv
5. monthly_usage.csv
6. plans.csv
7. raw_subscribers.csv
8. ticket_store.json
   
Create a .gitignore file in the project root and add the following in the .gitignore file and commit.
#Environment and secret files
.env

#Binary and cache files
data/care.db
__pycache__/

Create pytest.ini configuration file with the following settings and upload the pytest.ini file in the project root and commit.
[pytest]
pythonpath = .



Run the provided .py files to generate csv and json files that are the input files for the .py scripts written/developed for this project. Details below.


The following python scripts(.py files) already provided by the team:
1. generate_data.py
2. mock_api.py
3. mock_llm.py
4. run_queries.py

The following Python scripts (`.py` files) and project files were developed for this project:

1. `build_db.py` - To use `schema.sql` and build the `care.db` under the `data` folder (which is under the root folder).
2. `part_a_ingest.py` - Ingest data from `raw_subscribers`, `plans`, `agents`, `ticket_store`, and `monthly_usage` into tables in `care.db`.
3. `part_a_clean.py` - Implement data cleansing pipeline.
4. `part_b_reconcile.py` - Implement automated data reconciliation pipeline.
5. `schema.sql` - `care.db` database schema definition (DDL for 5 tables creation along with constraints).
6. `part_c_stats.py` - Implement a statistical analytics pipeline.
7. `charts.py` - Generate visual analytic plots.
8. `test_charts.py` - Automated testing of charts.
9. `part_d_model.py` - Implement the churn modeling machine learning pipeline.
10. `part_e_extract.py` - Runs fault-tolerant LLM extraction using schema-validated prompts, bounded retries (n attempts), and graceful record skipping on failure.
11. `rag.py` - Simulation of Retrieval Augmented Generation.
12. `pytest.ini` - Configuration settings.
13. `.gitignore` - Git ignore rules.
14. `data/` (CSV and JSON files) - Input files for `part_a_ingest.py`, `part_a_clean.py`, `part_b_reconcile.py`, `part_c_stats.py`, `part_d_model.py`, `part_e_extract.py`, `rag.py`, and `charts.py`.
15. `output/` (CSV and JSON files) - Output files from `part_a_ingest.py`, `part_a_clean.py`, `part_b_reconcile.py`, `part_c_stats.py`, `part_d_model.py`, `part_e_extract.py`, `rag.py`, and `charts.py`. 
16. app.py - Using streamlit, generate an UI for customer/user to query the chatbot(Airtel Care & Retension Desk Assistant) for getting answers pertaining to their query related to Airtel plans, billing and support etc. 
17. test_app.py - Automated testing of app.py using pytest,unittest and streamlit.testing/AppTest automated testing frameworks. 

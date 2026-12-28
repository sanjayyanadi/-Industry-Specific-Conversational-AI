# Admissions FAQ bot (Education)

Run in Google Colab with a T4 GPU, from inside this folder:

    !pip install -r requirements.txt
    !python make_sample.py      # once; skip after adding your own data/faq.csv
    !python prepare_data.py
    !python train.py
    !python evaluate_models.py
    !python app.py

Data format: topic_id, question, answer. Give all rewordings of one fact the same topic_id.

The sample data is fictional and tiny. It only tests that the code runs.

Limitation to study: splitting by topic means test facts are unseen, so a model cannot
know them from training. To measure factual recall, also test new wordings of trained
facts and report that separately. A retrieval step (RAG) is a natural extension.

## Research-paper documentation

Complete research and presentation documentation is available in `documentation/`:

- `Research_Paper.md`
- `Presentation_Slide_Outline.md`
- `Video_Script.md`
- `PROJECT_DOCUMENTATION.md`
- `References.md`

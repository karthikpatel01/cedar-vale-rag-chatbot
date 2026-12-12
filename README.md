# Cedar Vale College FAQ

A Streamlit chatbot that answers questions from a 12-row CSV about a fictional college. It cites the FAQ row used for each answer. If the retrieved rows cannot answer the question, it responds with “I could not find this information in the provided dataset.”

## Run on Windows

Use 64-bit Python 3.12. The models run locally on the CPU and require no API key. The first model load downloads about 600 MB from Hugging Face. Allow extra space for Python dependencies and available memory to load the generation model.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). The first question can take longer while the models download and load. Subsequent questions reuse the cached models and FAISS index. The model weights are cached by Hugging Face on disk. If you already have the model files, set `FAQ_EMBEDDING_MODEL` and `FAQ_LLM_MODEL` to their respective local folders before starting the app.

## How it works

1. **Load and clean the CSV.** Pandas reads `data/college_faq.csv`, trims whitespace, drops incomplete and duplicate question-answer rows, and checks that source IDs are unique.
2. **Prepare searchable documents.** Each short FAQ becomes one searchable document combining its topic, question, and answer. Its ID links the document to the original CSV row.
3. **Embed the documents.** Sentence Transformers uses [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) to build normalized vectors. The same model embeds each incoming question.
4. **Retrieve context.** FAISS finds up to four near matches using inner product, which is cosine similarity for normalized vectors. The app excludes candidates below 0.30. The score measures similarity and does not establish that a fact is present.
5. **Ask the language model to check the evidence.** Qwen2.5-0.5B-Instruct (Q4_K_M GGUF) judges each surviving FAQ row against the question. The highest-ranked row that passes the Yes/No score check supplies the answer. A near tie can pass only when the row's cosine similarity is at least 0.50. Hugging Face Transformers runs the model locally. [Model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF)
6. **Validate the answer.** The application accepts only an ID from the context it sent and quotes that row verbatim. If there is no usable candidate or the model declines, it returns the required fallback. An incorrect selection can still surface a real but irrelevant row. Questions requiring information from multiple rows are outside this implementation’s scope.
7. **Show the result.** Streamlit displays the answer, source ID, and an expandable list of retrieved rows with similarity scores. The chat session retains previous turns on screen. Ask each question in full because only the current question is sent to the model.

## Try it

| Question | Expected behavior |
|---|---|
| What courses does Cedar Vale College offer? | Lists B.Tech in Computer Science, BBA, and BCA from FAQ-01. |
| Can I live on campus as a student? | Finds the hostel policy in FAQ-04. |
| What is the hostel fee for international students? | Returns the exact fallback because the CSV contains no hostel price. |

## Verify the assignment

```powershell
.\.venv\Scripts\python.exe evaluate.py
```

The evaluation writes [test_report.md](test_report.md) with the question, expected answer, actual answer, source or refusal path, and grounding result for each case. It exits with a failure status if any case misses the expected result.

### Live screenshots

- [Home screen](screenshots/01-home.png)
- [Factual question with its source row](screenshots/02-factual-with-sources.png)
- [Paraphrased question](screenshots/03-paraphrased.png)
- [Unsupported question with the required fallback](screenshots/04-unsupported.png)

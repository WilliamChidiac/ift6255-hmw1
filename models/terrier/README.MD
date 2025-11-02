# Terrier Model Pipeline

This directory contains a set of Python scripts to automate the indexing, retrieval, and evaluation process using the Terrier IR platform. This approach provides a modular and configurable way to run information retrieval experiments.

## Prerequisites

- Python 3
- Terrier 5.5 (included in the `terrier-project-5.5` subdirectory)
- The required data files (collection, queries, qrels) must be located in the `../../data` directory relative to this `models/terrier` directory.

## Workflow Overview

The pipeline is a three-step process. Each step is handled by a dedicated Python script:

1.  **Indexing**: Create an index of the document collection using `index_configuration.py`.
2.  **Retrieval**: Run queries against an index using `run_retrieval.py`.
3.  **Evaluation**: Evaluate the retrieval results using `evaluation.py`.

---

## Step 1: Indexing (`index_configuration.py`)

This script configures and runs the Terrier indexing process. It automatically sets up the `terrier.properties` and `collection.spec` files, deletes any old index, and builds a new one based on your specifications.

### Usage

You can specify the stemmer and whether to use stopwords.

```bash
python3 index_configuration.py [options]
```

**Options:**
- `--stemmer`: The stemmer to use. Choices: `porter` (default), `weakporter`.
- `--use_stopwords`: A flag to indicate that stopwords should be used.

### Examples

**Create an index with the Porter stemmer and stopwords:**
```bash
python3 index_configuration.py --stemmer porter --use_stopwords
```
This will create an index at `./index/with_stemming_porter_with_stopwords/`.

**Create an index with the WeakPorter stemmer and no stopwords:**
```bash
python3 index_configuration.py --stemmer weakporter
```
This will create an index at `./index/with_stemming_weakporter_no_stopwords/`.

---

## Step 2: Retrieval (`run_retrieval.py`)

After creating an index, this script runs the retrieval process for all query topics (`1-50`, `51-100`, `101-150`). It configures Terrier to use a specific index and retrieval model, then saves the results.

### Usage

You must specify which index to use (by providing its stemmer and stopword configuration) and which retrieval model to apply.

```bash
python3 run_retrieval.py --stemmer [STEMMER] [--use_stopwords] --model [MODEL]
```

**Options:**
- `--stemmer`: The stemmer used for the target index (`porter`, `weakporter`, `none`).
- `--use_stopwords`: A flag to specify that the target index was built with stopwords.
- `--model`: The retrieval model to use (e.g., `BM25`, `TF_IDF`, `DPH`). Defaults to `BM25`.
- `--index_path` (optional): Directly specify the path to an index, overriding the path constructed from stemmer/stopwords arguments.

### Examples

**Run retrieval with BM25 on the index with Porter stemmer and stopwords:**
```bash
python3 run_retrieval.py --stemmer porter --use_stopwords --model BM25
```

**Run retrieval with TF_IDF on the index with no stemmer and no stopwords:**
```bash
python3 run_retrieval.py --stemmer none --model TF_IDF
```
The results will be saved in structured directories within `results/`, for example: `results/with_stemming_porter_with_stopwords/BM25/`.

---

## Step 3: Evaluation (`evaluation.py`)

This final script automates the evaluation of all retrieval results. It scans the `results/` directory, matches each result file with the appropriate qrels file, runs `trec_eval`, and saves the output in a structured format.

### Usage

The script can be run without arguments to evaluate all existing results.

```bash
python3 evaluation.py
```

### How it Works

The script will automatically find all result files in the `results/` directory and generate corresponding evaluation files in the `evaluation_results/` directory. The output structure mirrors the results directory, making it easy to compare different configurations.

For example, the evaluation for `results/with_stemming_porter_with_stopwords/BM25/results.1-50.txt` will be saved to `evaluation_results/with_stopwords/porter/BM25/terrier_evaluation.1-50.txt`.

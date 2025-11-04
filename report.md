# /home/williamchidiac001/udem/IR/assignements/hw1/REPORT.md

# Information Retrieval Systems Comparison Report

## Part 1: Models and Configurations implemented

### 1.1 Pyserini (Lucene-based)

Pyserini is a Python toolkit for reproducible information retrieval research with sparse and dense representations, built on top of Apache Lucene. It provides easy-to-use interfaces for indexing and searching document collections with support for various retrieval models.

**Indexation Methods:**
- Standard Lucene indexing with different stemming and stopwords options:
- Stemmers options: no stemmer, porter, krovetz
- Stopwords options: no stopwords, stoplist provided with data

**Retrieval Models:**
- BM25 (Best Match 25)
- QLD (Query Likelyhood with Dirichlet Smoothing)

**Note on "hyper-parameters" for retrieval models:**
- The pyserini online documentation is incomplete and not up-to-date with latest pyserini version. Making very difficult to just run experiments with very granular or niche parameters.
- However we did find a guideline on how to modify the $k$ and $b$ hyper-parameters of the BM25 model, but decided not to include the results in the report since we did not use them in other tools such as terrier or lucene, mainly due to poor documentation.

---

### 1.2 Terrier

Terrier (Terabyte Retriever) is a modular platform for rapid development of large-scale information retrieval applications. It provides comprehensive indexing and retrieval functionalities with support for various weighting models and query expansion techniques.

**Indexation Methods:**
- Standard Lucene indexing with different stemming and stopwords options:
- Stemmers options: no stemmer, porter, krovetz
- Stopwords options: no stopwords, stoplist provided with data

**Retrieval Models:**
- BM25
- TF-IDF

---

## Part 2: Evaluation Metrics

### 2.1 TREC_eval Overview

TREC_eval is the standard evaluation tool used in information retrieval research, originally developed for the Text REtrieval Conference (TREC). It compares information retrieval systems against human relevance judgments (qrels) to compute various effectiveness metrics.

### 2.2 Key Metrics Explained

### Basic Counts

- **runid** : Identifier for the retrieval run (here: "Anserini")
- **num_q** : Number of queries evaluated (45 queries)
- **num_ret**: Total number of documents retrieved across all queries (42,386 docs)
- **num_rel**: Total number of relevant documents in the collection (2,920 docs)
- **num_rel_ret**: Number of relevant documents that were retrieved (942 docs)

### Summary Metrics

- **map (Mean Average Precision)**: Average of precision values at each relevant document position. Considers both precision and recall. Range: 0-1, higher is better.
- **gm_map (Geometric Mean MAP)**: Geometric mean of average precision across queries. More sensitive to poor performance on individual queries.
- **Rprec (R-Precision)**: Precision at R documents, where R = number of relevant docs for that query. Measures precision at natural cutoff.
- **bpref (Binary Preference)**: Measures how many relevant documents are ranked higher than irrelevant ones. Robust to incomplete relevance judgments.
- **recip_rank (Mean Reciprocal Rank)**: Average of 1/rank of first relevant document. Useful for tasks where users want one good answer quickly.

### Precision Metrics

- **iprec_at_recall_X.XX**: Precision at different recall levels (0%, 10%, 20%...100%). Shows precision-recall tradeoff. Used to plot precision-recall curves.
- **P_X**: Precision at top $X$ documents

-> P@10 = 0.0867 means ~8.67% of top-10 results are relevant on average.

---
## Part 3: Experiment setup

- **Data Collection**: http://www-labs.iro.umontreal.ca/~nie/IFT6255/AP/AP.tar
- **Query files also refered as topics**: http://www-labs.iro.umontreal.ca/~nie/IFT6255/AP/[topics.1-50.txt, topics.51-100.txt, topics.101-151.txt]
- **Human Judgement Files (qrels)**: http://www-labs.iro.umontreal.ca/~nie/IFT6255/AP/[qrels.1-50.AP8890, qrels.51-100.AP8890, qrels.101-151.AP8890]

### pyserini pipeline explanation
```
python run_pyserini.py --help 
```

### terrier pipeline explanation
```
# indexing
python indexing_configuration.py --help

# retrieval 
python run_retrieval.py --help

# evaluation 
python evaluation.py --help
```

### Lucene explanation
the pipeline is not fully implemented but managed to get run it on the terminal and extract results

## Part 4: Results Comparison and Analysis

### 4.1 Results Grid

As discussed previously, the trec_eval tool computes multiple metrics, here is a piece of subset of all the metrics computes over all the configuration.

| tool | stopwords | stemmer | model | P_10 | P_100 | map |
|------|-----------|---------|-------|------|-------|------|
| terrier |  No | porter | BM25 | 0.1313 | 0.0965 | 0.0672 |
| pyserini | No | porter | BM25 | 0.3445 | 0.2387 | 0.1994 |
| terrier |  No | porter | TF_IDF | 0.1620 | 0.1068 | 0.0753 |
| pyserini | No | porter | QLD | 0.3540 | 0.2395 | 0.1982 |
| terrier |  No | weakporter | BM25 | 0.1313 | 0.0965 | 0.0667 |
| terrier |  No | weakporter | TF_IDF | 0.1600 | 0.1075 | 0.0753 |
| pyserini | No | krovetz | BM25 | 0.1745 | 0.1215 | 0.0992 |
| pyserini | No | krovetz | QLD | 0.1729 | 0.1191 | 0.0980 |
| pyserini | No | no_stemming | BM25 | 0.3445 | 0.2387 | 0.1994 |
| pyserini | No | no_stemming | QLD | 0.3540 | 0.2395 | 0.1982 |
| terrier |  Yes | porter | BM25 | 0.1487 | 0.1053 | 0.0745 |
| pyserini | Yes | porter | BM25 | 0.3351 | 0.2340 | 0.1944 |
| terrier |  Yes | porter | TF_IDF | 0.1493 | 0.1038 | 0.0708 |
| pyserini | Yes | porter | QLD | 0.3373 | 0.2349 | 0.1929 |
| terrier |  Yes | weakporter | BM25 | 0.1527 | 0.1051 | 0.0747 |
| terrier |  Yes | weakporter | TF_IDF | 0.1553 | 0.1032 | 0.0708 |
| pyserini | Yes | krovetz | BM25 | 0.1694 | 0.1222 | 0.0992 |
| pyserini | Yes | krovetz | QLD | 0.1664 | 0.1187 | 0.0982 |
| pyserini | Yes | no_stemming | BM25 | 0.3351 | 0.2340 | 0.1944 |
| pyserini | Yes | no_stemming | QLD | 0.3373 | 0.2349 | 0.1929 |

### 3.2 Empirical Observations

#### Best Performing Configurations:
#### Configuration 1:
- **System:** Pyserini
- **Model:** BM25 with unknown $k$, $b$ paramters 
- **Index Config:** no stopwords, no stemming or porter
- **MAP:** 0.1994
- **P_10 / P_100:** 0.3445 / 0.2387

#### Configuration 2:
- **System:** Pyserini
- **Model:** Query Likelihood with Dirichlet Smoothing (QLD)
- **Parameters:** no_stopwords, no stemming or porter
- **MAP:** 0.1982
- **P_10 / P_100:** 0.3540 / 0.2395


**Analysis:** First of all, let's discuss why do the top 2 best configuration have the exact same results. We think that by default the pyserini tool applies the porter stemmer eventhough we believe we followed the exact instructions in the documentation to apply no stemmer. The consistantly higher $P_K$ for QDL shows that this configuation is better if we care about immediate precision, such as web searchs where the important is to extract rank the most relevant documents higher. While the BM25 configuration is better if we don't care about the ranking of the relevant documents, but we focus on these documents being into the retrieved batch of documents.


#### Parameter Sensitivity Analysis

**Stemming Impact:**
- **No stemming:** Achieves the best results across both BM25 (MAP: 0.1994) and QLD (MAP: 0.1982) with Pyserini
- **Porter stemming:** Maintains competitive performance (MAP: 0.1994 for BM25, 0.1982 for QLD), weakPorter stemmer is just a softer implementation of Porter.
- **Krovetz stemming:** Significantly degrades performance (MAP drops to ~0.0992 for BM25)
- **Analysis:** Assuming that in the context of pyserini the no stemming option still performs a porter stemming. We can say that the collection we are using along with the trec queries given, benefits a more aggressive stemming method since porter stems words without any prior to the actual meaning of the word while the krovetz stemmer applies a softer stemming to words by only stemming to valid dictionary words


**Stopword Removal Impact:**
- **Without stopwords:** Achieves highest scores (P@10: 0.3540, MAP: 0.1982)
- **With stopwords:** Slight degradation (P@10: 0.3373, MAP: 0.1929)
- **Impact:** Minimal difference.
- **Analysis:** Looking at these observations, it would be recommand to not use a stolist if we are only looking at the performance. However the minimal difference means that in practice, any options can be considered. It is worth noting that applying a stoplist reduces the vocabulary length, hence improving the size of the indexed collection


#### Model Comparison
- **BM25 vs QLD:** QLD slightly outperforms BM25 in P@10 (0.3540 vs 0.3445) but BM25 has marginally better MAP (0.1994 vs 0.1982). The differences are minimal (<1%), suggesting both models are equally effective for this collection.
- **BM25 vs TF-IDF (Terrier only):** BM25 consistently outperforms TF-IDF across all configurations. TF-IDF achieves best MAP of 0.0753 compared to BM25's 0.0745 (Terrier with stopwords), but both significantly underperform Pyserini implementations.
- **System-level differences:** Pyserini dramatically outperforms Terrier (MAP: ~0.19 vs ~0.07), likely due to implementation differences, indexing strategies, or default parameter tuning. 

---

## Part 5: Cross-System Analysis

### 5.1 Implementation Differences

Despite using the same theoretical model (e.g., BM25), different systems produce varying results due to:

#### 5.1.1 Tokenization and Text Processing

**Pyserini/Lucene:**
Based on Lucene's documentation and codebase, the StandardAnalyzer (default)

**Terrier:**
Based on Terrier's documentation, the default tokenization is done using EnglishTokeniser (default)

**Possible Differences:**
- The documentation of these 2 systems is really hard to follow and fully comprehend, but using different tokenizer means that we are potentially processing ponctuation, number and special characters differently. This can have a substential impact on the final index collections with different vocabularies affecting term matching, hence changing the end results.
- These are asssumptions, and we can't know the exact tokenization differences without comparing vocabulary files from both systems. Whether these differences account for 5%, 15%, or more of the performance gap is unknown.

#### 5.1.2 BM25 Parameter Defaults
**Major Factor:** The systems likely use different default values for BM25 parameters
- while we could have modified the $k$, $b$ values for the pyserini, it would not have been useful for the comparison with pyserini since the default parameter's value were not given in the doc.
- These parameter differences on there own could cause a huge performance gap.

#### 5.1.3 Query Processing Differences
- while by default both system use a query processing pipeline of matching and weighting, terrier's main focus and use cases is for real-world applications. The system was designed to be scalable. That being said, it is possible that there implementation is more memory and time efficient making it worse when comparing raw retrieval performance. However, pyserini is a python toolkit for reproducible IR research. This means that the system is not intended to be used in a none sandbox environment, meaning that solutions can be implemented disregarding computational cost and memory usage. 


## Extra info 
all result can be found inside the evaluation_results folder.
all system used and there implementation can be found inside the models folder.
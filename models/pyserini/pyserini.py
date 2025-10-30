import os 
from pathlib import Path
import argparse
import sys
from pyserini.search.lucene import LuceneSearcher
from pyserini.analysis import Analyzer, get_lucene_analyzer

DATA_PATH = Path('../../data')
INDEX_PATH = Path('./index')
RESULT_PATH = Path('./results')
COLLECTION_PATH = DATA_PATH / 'collection'
STOPWORDS_PATH = DATA_PATH / 'stopwords/stop_words.txt'

PYTHON = sys.executable

class Lucene:
    def __init__(self, index_path : Path = INDEX_PATH, collection_path: Path = COLLECTION_PATH, stemmer: str = None, stopwords_path: Path = STOPWORDS_PATH, n_threads: int = 1):
        new_index_path = index_path / f"{f'with_stemming_{stemmer}' if stemmer else 'no_stemming'}_{'with_stopwords' if stopwords_path is not None else 'no_stopwords'}"
        self.index_path = new_index_path
        self.collection_path = collection_path
        self.stemmer = stemmer
        self.stopwords_path = stopwords_path
        self.n_threads = n_threads

    def create_index(self):
        cmd = f'{PYTHON} -m pyserini.index.lucene \
                         -collection TrecCollection \
                         -input {self.collection_path} \
                         -index {self.index_path} \
                         -generator DefaultLuceneDocumentGenerator \
                         -threads {self.n_threads} '
        if self.stopwords_path is not None:
            cmd += '-stopwords ' + str(self.stopwords_path) + ' '
        else:
            cmd += '-keepStopwords '
        if self.stemmer:
            cmd += f' -stemmer {self.stemmer}'
        r = os.system(cmd)
        if r != 0:
            raise RuntimeError("Indexing failed")
        else:
            print("Indexing completed successfully")
    

    def search(self, query: str, top_k: int = 10):
        searcher = LuceneSearcher(str(self.index_path))
        hits = searcher.search(query, top_k)
        results = []
        for hit in hits:
            doc = searcher.doc(hit.docid)
            results.append({
                'docid': hit.docid,
                'score': hit.score,
                'contents': doc.raw() if doc else None
            })
        return results
     
def run_search_pipeline(lucene_model: Lucene, topics_path: Path, output_path: Path, top_k: int = 1000):
    """
    Parses topics, runs search for each, and saves results in TREC format.
    """
    output_path = RESULT_PATH / output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # 1. Parse topics
    topics = {}
    with open(topics_path, 'r') as f:
        content = f.read()
    
    for topic_block in content.split('<top>'):
        if '<num>' not in topic_block:
            continue
        
        num_start = topic_block.find('<num> Number: ') + len('<num> Number: ')
        num_end = topic_block.find('\n', num_start)
        topic_id = topic_block[num_start:num_end].strip()

        title_start = topic_block.find('<title> Topic: ') + len('<title> Topic: ')
        title_end = topic_block.find('\n', title_start)
        topic_title = topic_block[title_start:title_end].strip()
        
        if topic_id and topic_title:
            topics[topic_id] = topic_title

    print(f"Parsed {len(topics)} topics from {topics_path}")

    # 2. Run search and write results
    system_name = lucene_model.index_path.name  # Use index name as system name
    with open(output_path, 'w') as f_out:
        for topic_id, query in topics.items():
            print(f"Searching for topic {topic_id}: '{query}'")
            results = lucene_model.search(query, top_k=top_k)
            for i, hit in enumerate(results):
                rank = i + 1
                f_out.write(f"{topic_id} Q0 {hit['docid']} {rank} {hit['score']} {system_name}\n")
    
    print(f"Search results saved to {output_path}")

def evaluate_results(judgement_file: Path, results_file: Path):
    """
    Parses judgement and results files to calculate and print evaluation metrics.
    """
    # 1. Parse judgement file (qrels)
    qrels = {}
    with open(judgement_file, 'r') as f:
        for line in f:
            topic_id, _, doc_id, relevance = line.strip().split()
            topic_id = str(int(topic_id))  # Normalize topic ID
            if topic_id not in qrels:
                qrels[topic_id] = {}
            # Consider relevant if relevance is > 0
            if int(relevance) > 0:
                qrels[topic_id][doc_id] = int(relevance)

    # 2. Parse results file
    results = {}
    with open(results_file, 'r') as f:
        for line in f:
            topic_id, _, doc_id, rank, score, _ = line.strip().split()
            topic_id = str(int(topic_id))  # Normalize topic ID
            if topic_id not in results:
                results[topic_id] = []
            results[topic_id].append(doc_id)

    # 3. Calculate metrics
    average_precisions = []
    reciprocal_ranks = []
    precisions_at_5 = []
    precisions_at_10 = []

    sorted_topic_ids = sorted(results.keys(), key=int)

    for topic_id in sorted_topic_ids:
        ranked_docs = results[topic_id]
        if topic_id not in qrels:
            continue

        relevant_docs = qrels[topic_id]
        if not relevant_docs:
            # No relevant documents for this topic, so metrics are 0
            average_precisions.append(0.0)
            reciprocal_ranks.append(0.0)
            precisions_at_5.append(0.0)
            precisions_at_10.append(0.0)
            continue

        # --- Average Precision ---
        precisions = []
        relevant_hits = 0
        for i, doc_id in enumerate(ranked_docs):
            if doc_id in relevant_docs:
                relevant_hits += 1
                precisions.append(relevant_hits / (i + 1))
        
        if precisions:
            average_precisions.append(sum(precisions) / len(relevant_docs))
        else:
            average_precisions.append(0.0)

        # --- Reciprocal Rank ---
        for i, doc_id in enumerate(ranked_docs):
            if doc_id in relevant_docs:
                reciprocal_ranks.append(1 / (i + 1))
                break
        else:  # No relevant doc found
            reciprocal_ranks.append(0.0)

        # --- Precision@k ---
        p_at_5 = len([doc for doc in ranked_docs[:5] if doc in relevant_docs]) / 5
        precisions_at_5.append(p_at_5)

        p_at_10 = len([doc for doc in ranked_docs[:10] if doc in relevant_docs]) / 10
        precisions_at_10.append(p_at_10)

    # 4. Print results
    print("\n--- Evaluation Metrics ---")
    if not average_precisions:
        print("No matching topics found between results and judgement file. Cannot calculate metrics.")
    else:
        print(f"Mean Average Precision (MAP): {sum(average_precisions) / len(average_precisions):.4f}")
        print(f"Mean Reciprocal Rank (MRR):   {sum(reciprocal_ranks) / len(reciprocal_ranks):.4f}")
        print(f"Precision@5:                  {sum(precisions_at_5) / len(precisions_at_5):.4f}")
        print(f"Precision@10:                 {sum(precisions_at_10) / len(precisions_at_10):.4f}")
    print("--------------------------\n")

        
def main():
    parser = argparse.ArgumentParser(description="Create Lucene Index")
    parser.add_argument('--index', action='store_true', help='Whether to create the index')
    parser.add_argument('--index_path', type=str, default=str(INDEX_PATH), help='Path to store the index')
    parser.add_argument('--collection_path', type=str, default=str(COLLECTION_PATH), help='Path to the collection')
    parser.add_argument('--stemmer', type=str, default=None, help='Stemmer to use')
    parser.add_argument('--stopwords', type=str, default=None, help='list of stopwords to use')
    parser.add_argument('--n_threads', type=int, default=1, help='Number of threads to use')
    
    parser.add_argument('--search_topics', type=str, default=None, help='Path to a TREC topics file to run a search pipeline.')
    parser.add_argument('--output_file', type=str, default='results.txt', help='Output file for search pipeline results.')
    parser.add_argument('--top_k', type=int, default=10, help='Number of top results to return for the query')

    parser.add_argument('--evaluate', type=str, default=None, help='Path to a results file to evaluate.')
    parser.add_argument('--judgement_file', type=str, default=None, help='Path to the judgement file (qrels) for evaluation.')
    args = parser.parse_args()
    
    Lucene_model = Lucene(
        index_path=Path(args.index_path),
        collection_path=Path(args.collection_path),
        stemmer=args.stemmer,
        stopwords_path=Path(args.stopwords) if args.stopwords else None,
        n_threads=args.n_threads
    )
    if args.index:
        Lucene_model.create_index()
            
    if args.search_topics:
        run_search_pipeline(
            lucene_model=Lucene_model,
            topics_path=Path(args.search_topics),
            output_path=Path(args.output_file),
            top_k=args.top_k
        )

    if args.evaluate:
        if not args.judgement_file:
            raise ValueError("A judgement file must be provided with --judgement_file for evaluation.")
        evaluate_results(
            judgement_file=Path(args.judgement_file),
            results_file=Path(args.evaluate)
        )

if __name__ == "__main__":
    main()



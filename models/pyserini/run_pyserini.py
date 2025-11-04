import os 
from pathlib import Path
import argparse
import sys
from typing import List
current_dir = Path(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = current_dir / Path('../../data')
INDEX_PATH = current_dir / Path('./index')
RESULT_PATH = current_dir / Path('./results')
COLLECTION_PATH = DATA_PATH / 'collection'
QUERIES_PATH = DATA_PATH / 'queries'
QRELS_PATH = DATA_PATH / 'judgement'
QUERIES_FILES = ['topics.1-50.trec', 'topics.51-100.trec', 'topics.101-150.trec']
STOPWORDS_PATH = DATA_PATH / 'stopwords/stop_words'
EVALUATION_PATH = current_dir / Path('../../evaluation_results')

PYTHON = sys.executable

class LuceneIndexer:
    def __init__(self, collection_path: Path, index_path: Path, stemmer: str, stopwords_path: Path , n_threads: int ):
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
            
class LuceneSearcher:
    def __init__(self, index_path: Path, topics: Path, stemmer: str, stopwords_path: Path, output_folder: Path, model:str, hits:int, qrels_folder:Path, output_format:str='trec'):
        self.index_path = index_path
        self.topics = topics
        self.stemmer = stemmer
        self.stopwords_path = stopwords_path
        self.model = model
        self.hits = hits
        self.output_format = output_format
        self.qrels_folder = qrels_folder
        index_basename = os.path.basename(os.path.normpath(self.index_path))
        self.output_folder = output_folder / index_basename / self.model
        if not self.output_folder.exists():
            os.makedirs(self.output_folder)

    def _trec_search(self, topic_file:str, output_file:str):
        print(f"Beginning search on query file: {topic_file}")
        cmd = f'{PYTHON} -m pyserini.search.lucene \
                         --index {self.index_path} \
                         --topics {topic_file} \
                         --output {self.output_folder / output_file} \
                         --hits {self.hits} \
                         --output-format {self.output_format} \
                         --{self.model.lower()}'
        if self.stopwords_path is not None:
            cmd += ' --stopwords ' + str(self.stopwords_path) + ' '
        r = os.system(cmd)
        if r != 0:
            raise RuntimeError("Search failed")
        else:
            print(f"Search completed successfully, results saved to {self.output_folder / output_file}")

    def run_search(self):
        results_files = []
        topics = [os.path.basename(self.topics)]
        if self.topics.is_dir():
            topics = os.listdir(self.topics)
        for topic_file in topics:
            full_topic_path = self.topics / topic_file
            output_file_name = topic_file.replace("topics", "results")
            self._trec_search(full_topic_path, output_file_name)
            results_files.append(self.output_folder / output_file_name)
        return results_files

    def eval_search(self, results_files : List[Path]):
        for results_file in results_files:
            res_name = os.path.basename(results_file)
            qrels_file_name = res_name.replace("results", "qrels").replace("trec", "AP8890")
            qrels_file_path = self.qrels_folder / qrels_file_name
            if not qrels_file_path.exists():
                print(f"Qrels file {qrels_file_path} not found, skipping evaluation for {results_file}")
                continue
            print(f"Evaluating results file: {results_file} against qrels: {qrels_file_path}")
            evaluation_path = EVALUATION_PATH / ('no_stopwords' if self.stopwords_path is None else 'with_stopwords') / ('no_stemming' if self.stemmer is None else self.stemmer) / self.model / res_name.replace("results", "pyserini_evaluation").replace("trec", "txt")
            if evaluation_path.parent and not evaluation_path.parent.exists():
                os.makedirs(evaluation_path.parent, exist_ok=True)
            cmd = f'{PYTHON} -m pyserini.eval.trec_eval {qrels_file_path} {results_file} > {evaluation_path}'
            r = os.system(cmd)
            if r != 0:
                raise RuntimeError("Evaluation failed")
            else:
                print(f"Evaluation completed successfully, results saved to {evaluation_path}")
            
def run_config(
    index : bool = True,
    search : bool = True,
    collection_path : Path = COLLECTION_PATH,
    index_path : Path = INDEX_PATH,
    topics_path : Path = QUERIES_PATH,
    stopwords_path : Path = STOPWORDS_PATH,
    output_folder : Path = RESULT_PATH,
    qrels_folder : Path = QRELS_PATH,
    stemmer : str = 'porter',
    model : str = 'BM25',
    n_threads : int = 4,
    hits : int = 1000
):
    if index:
        indexer = LuceneIndexer(
            collection_path=collection_path,
            index_path=index_path,
            stemmer=stemmer,
            stopwords_path=stopwords_path,
            n_threads=n_threads
        )
        indexer.create_index()
    
    if search:
        searcher = LuceneSearcher(
            index_path=index_path / f"{'with_stemming_' + stemmer if stemmer else 'no_stemming'}_{'with_stopwords' if stopwords_path is not None else 'no_stopwords'}",
            topics=topics_path,
            stemmer=stemmer,
            stopwords_path=stopwords_path,
            output_folder=output_folder,
            model=model,
            hits=hits,
            qrels_folder=qrels_folder
        )
        res_files = searcher.run_search()
        searcher.eval_search(res_files)
        
def main():
    parser = argparse.ArgumentParser(
        description="Pyserini Indexing and Retrieval Pipeline",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument('--run-all-config', action='store_true', help='Run all possible indexing and searching configurations')
    parser.add_argument('--index', action='store_true', help='Apply indexing step')
    parser.add_argument('--search', action='store_true', help='Apply search step')
    parser.add_argument('--collection_path', type=str, default=str(COLLECTION_PATH), help='Path to the document collection')
    parser.add_argument('--index_path', type=str, default=str(INDEX_PATH), help='Path to store the index')
    parser.add_argument('--topics_path', type=str, default=str(QUERIES_PATH), help='Path to the topics/queries')
    parser.add_argument('--stopwords_path', type=str, default=str(STOPWORDS_PATH), help='Path to the stopwords file or "none" for no stopwords')
    parser.add_argument('--output_folder', type=str, default=str(RESULT_PATH), help='Folder to save search results')
    parser.add_argument('--qrels_folder', type=str, default=str(QRELS_PATH), help='Folder to save qrels files')
    parser.add_argument('--stemmer', type=str, default='porter',choices=['porter', 'krovetz', 'none'], help='Stemmer to use (e.g., porter, krovetz, none)')
    parser.add_argument('--model', type=str, default='BM25', choices=['BM25', 'QLD'], help='Retrieval model to use (e.g., BM25, RM3, ROCCHIO, QLD)')
    parser.add_argument('--n_threads', type=int, default=4, help='Number of threads for indexing')
    parser.add_argument('--hits', type=int, default=1000, help='Number of hits to retrieve per query')

    args = parser.parse_args()
    
    if args.run_all_config:
        print("Running all indexing and searching configurations...")
        for stemmer_choice in ['porter', 'krovetz', 'none']:
            for stopwords_choice in [str(STOPWORDS_PATH), 'none']:
                current_stemmer = stemmer_choice if stemmer_choice != 'none' else None
                current_stopwords = stopwords_choice if stopwords_choice != 'none' else None
                if args.index:
                    run_config(
                        index=True,
                        search=False,
                        collection_path=Path(args.collection_path),
                        index_path=Path(args.index_path),
                        topics_path=Path(args.topics_path),
                        stopwords_path=Path(current_stopwords) if current_stopwords else None,
                        output_folder=Path(args.output_folder),
                        qrels_folder=Path(args.qrels_folder),
                        stemmer=current_stemmer,
                    )
                if args.search:
                    for model_choice in ['BM25', 'QLD']:

                        print(f"----- Running Configuration -----")
                        print(f"Stemmer: {stemmer_choice}, Stopwords: {stopwords_choice != 'none'}, Model: {model_choice}")


                        run_config(
                            index=False,
                            search=True,
                            collection_path=Path(args.collection_path),
                            index_path=Path(args.index_path),
                            topics_path=Path(args.topics_path),
                            stopwords_path=Path(current_stopwords) if current_stopwords else None,
                            output_folder=Path(args.output_folder),
                            qrels_folder=Path(args.qrels_folder),
                            stemmer=current_stemmer,
                            model=model_choice,
                            n_threads=args.n_threads,
                            hits=args.hits
                        )
        print("----- All configurations completed. -----")
    else:
        if args.stopwords_path.lower() == 'none':
            args.stopwords_path = None
        run_config(
            index=args.index,
            search=args.search,
        collection_path=Path(args.collection_path),
        index_path=Path(args.index_path),
        topics_path=Path(args.topics_path),
        stopwords_path=Path(args.stopwords_path) if args.stopwords_path else None,
        output_folder=Path(args.output_folder),
        qrels_folder=Path(args.qrels_folder),
        stemmer=args.stemmer,
        model=args.model,
        n_threads=args.n_threads,
        hits=args.hits,
    )
    
if __name__ == '__main__':
    main()
output_dir=$1

# Indexing with all possible configurations
# python index_configuration.py --collection_path ../../data/collection --use_stopwords --stemmer weakporter
# python index_configuration.py --collection_path ../../data/collection --use_stopwords --stemmer porter
# python index_configuration.py --collection_path ../../data/collection --stemmer weakporter
# python index_configuration.py --collection_path ../../data/collection --stemmer porter

# Retrieval with all configurations for all indexes
python run_retrieval.py --queries_folder ../../data/queries --use_stopwords --stemmer weakporter --model BM25
python run_retrieval.py --queries_folder ../../data/queries --use_stopwords --stemmer porter --model BM25
python run_retrieval.py --queries_folder ../../data/queries --stemmer weakporter --model BM25
python run_retrieval.py --queries_folder ../../data/queries --stemmer porter --model BM25

python run_retrieval.py --queries_folder ../../data/queries --use_stopwords --stemmer weakporter --model TF_IDF
python run_retrieval.py --queries_folder ../../data/queries --use_stopwords --stemmer porter --model TF_IDF
python run_retrieval.py --queries_folder ../../data/queries --stemmer weakporter --model TF_IDF
python run_retrieval.py --queries_folder ../../data/queries --stemmer porter --model TF_IDF

# Evaluation for all configurations
python evaluation.py --results_dir ./results --qrels_dir ../../data/judgement --output_dir $output_dir
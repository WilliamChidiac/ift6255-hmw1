import os
import argparse
import subprocess
import re
from pathlib import Path

def run_evaluation(results_dir: Path, qrels_dir: Path, output_dir: Path):
    """
    Runs trec_eval on all result files in a directory, matching them
    with the corresponding qrels file, and saves the output to a
    structured directory.
    """
    terrier_base_path = Path(__file__).parent / 'terrier-project-5.5'
    trec_eval_executable = terrier_base_path / 'bin' / 'trec_eval'

    if not trec_eval_executable.exists():
        print(f"Error: trec_eval not found at {trec_eval_executable}")
        return

    os.makedirs(output_dir, exist_ok=True)

    for root, dirs, files in os.walk(results_dir):
        for file in files:
            match = re.search(r'results\.(\d+-\d+)\.txt$', file)
            if match:
                query_range = match.group(1)
                results_file_path = os.path.join(root, file)
                
                # Construct the output path based on the results path
                config_path = os.path.relpath(root, results_dir)
                path_parts = config_path.split(os.path.sep)
                
                model = path_parts[-1]
                stem_stop_info = path_parts[0]

                # Determine stopwords presence
                stopwords_or_not = "with_stopwords" if "with_stopwords" in stem_stop_info else "no_stopwords"

                # Determine stemming method
                if "no_stemming" in stem_stop_info:
                    stemming_method = "no_stemming"
                else:
                    stemmer_match = re.search(r'with_stemming_(\w+)_', stem_stop_info)
                    if stemmer_match:
                        stemming_method = stemmer_match.group(1).split('_')[0]
                    else:
                        stemming_method = "unknown_stemmer"

                # Create the new directory structure
                new_output_dir = os.path.join(output_dir, stopwords_or_not, stemming_method, model)
                os.makedirs(new_output_dir, exist_ok=True)
                
                output_filename = f'terrier_Desc_Narr_evaluation.{query_range}.txt'
                output_file_path = os.path.join(new_output_dir, output_filename)

                # Construct the expected qrels filename and path
                qrels_filename = f'qrels.{query_range}.AP8890.formatted'
                qrels_file_path = os.path.join(qrels_dir, qrels_filename)

                if not os.path.exists(qrels_file_path):
                    warning_msg = f"Warning: Matching qrels file '{qrels_filename}' not found in '{qrels_dir}'. Skipping evaluation for '{results_file_path}'."
                    print(warning_msg)
                    with open(output_file_path, 'w') as f_out:
                        f_out.write(f"--- SKIPPED: {results_file_path} ---\n")
                        f_out.write(f"{warning_msg}\n\n")
                    continue

                command = [trec_eval_executable, qrels_file_path, results_file_path]
                
                print(f"Evaluating {results_file_path} against {qrels_filename}...")
                
                try:
                    result = subprocess.run(command, capture_output=True, text=True, check=True)
                    
                    with open(output_file_path, 'w') as f_out:
                        f_out.write(f"--- Results for {results_file_path} ---\n")
                        f_out.write(result.stdout)
                        f_out.write("\n\n")
                    
                    print(f"Successfully evaluated and saved to {output_file_path}")

                except subprocess.CalledProcessError as e:
                    error_output = e.stderr if e.stderr else "No stderr output."
                    with open(output_file_path, 'w') as f_out:
                        f_out.write(f"--- Error evaluating {results_file_path} ---\n")
                        f_out.write(error_output)
                        f_out.write("\n\n")
                    print(f"Error evaluating {results_file_path}: {error_output.strip()}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Run trec_eval on Terrier results.")
    parser.add_argument('--results_dir', type=str, default='./results',
                        help='Directory containing the result files.')
    parser.add_argument('--qrels_dir', type=str, default='../../data/judgement/',
                        help='Directory containing the TREC qrels files.')
    parser.add_argument('--output_dir', type=str, default='../../evaluation_results',
                        help='Directory to save the evaluation output files.')

    args = parser.parse_args()

    script_dir = os.path.dirname(__file__)
    results_dir_abs = os.path.abspath(os.path.join(script_dir, args.results_dir))
    qrels_dir_abs = os.path.abspath(os.path.join(script_dir, args.qrels_dir))
    output_dir_abs = os.path.abspath(os.path.join(script_dir, args.output_dir))

    run_evaluation(results_dir_abs, qrels_dir_abs, output_dir_abs)

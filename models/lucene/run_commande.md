:: ================================================================
:: PIPELINE COMPLET LUCENE PUR JAVA — TOUS LES MODÈLES
:: ================================================================
:: Étape 0 — CCompilation du fichier java 

javac -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur.java

:: Étape 1 — Création de l’index Lucene avec stopwords
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur ./index ../../data/collection "" ./results/temp.txt 1000 ""

:: BM25
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur ./index ../../data/collection ../../data/queries/topics.1-50.txt results/run_bm25.txt 1000 ../../data/judgement/qrels.1-50.AP8890

:: Classic
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur ./index ../../data/collection ../../data/queries/topics.1-50.txt results/run_classic.txt 1000 ../../data/judgement/qrels.1-50.AP8890

:: LMDirichlet
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur ./index ../../data/collection ../../data/queries/topics.1-50.txt results/run_lmdirichlet.txt 1000 ../../data/judgement/qrels.1-50.AP8890

:: LMJelinekMercer
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur ./index ../../data/collection ../../data/queries/topics.1-50.txt results/run_lmjelinek.txt 1000 ../../data/judgement/qrels.1-50.AP8890

:: Fin du pipeline
echo ===================== Pipeline terminé =====================
pause





NEW 
:: ------------------------------------------------------------
:: 1️⃣ Compilation du code Java
:: ------------------------------------------------------------
javac -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur.java

:: ------------------------------------------------------------
:: 2️⃣ Création de l’index (si nécessaire)
:: ------------------------------------------------------------
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index C:\Users\Admin\Downloads\ift6255_aut_2025\data\collection "" "" 1000



:: ------------------------------------------------------------
:: 3️⃣ Recherche + Évaluation pour tous les modèles
:: ------------------------------------------------------------
java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index C:\Users\Admin\Downloads\ift6255_aut_2025\data\collection C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt C:\Users\Admin\Downloads\ift6255_aut_2025\data\judgement\qrels.1-50.AP8890 1000


(pyserini_env) C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene>javac -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur.java

(pyserini_env) C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene>java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index C:\Users\Admin\Downloads\ift6255_aut_2025\data\collection "" "" 1000
?? Index: C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index
?? Collection: C:\Users\Admin\Downloads\ift6255_aut_2025\data\collection
?? Topics: N/A
?? Qrels: N/A
nov. 01, 2025 5:33:17 P.M. org.apache.lucene.internal.vectorization.VectorizationProvider lookup
AVERTISSEMENT: Java vector incubator module is not readable. For optimal vector performance, pass '--add-modules jdk.incubator.vector' to enable Vector API.
Index créé avec succès dans : C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index

(pyserini_env) C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene>java -cp "C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\lib\*;." LucenePur C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index C:\Users\Admin\Downloads\ift6255_aut_2025\data\collection C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt C:\Users\Admin\Downloads\ift6255_aut_2025\data\judgement\qrels.1-50.AP8890 1000
?? Index: C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index
?? Collection: C:\Users\Admin\Downloads\ift6255_aut_2025\data\collection
?? Topics: C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt
?? Qrels: C:\Users\Admin\Downloads\ift6255_aut_2025\data\judgement\qrels.1-50.AP8890
Index déjà existant : C:\Users\Admin\Downloads\ift6255_aut_2025\models\lucene\index

================ Running model: BM25 ================

Recherche avec modèle : bm25
? 50 requêtes chargées depuis C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt
nov. 01, 2025 6:47:20 P.M. org.apache.lucene.internal.vectorization.VectorizationProvider lookup
AVERTISSEMENT: Java vector incubator module is not readable. For optimal vector performance, pass '--add-modules jdk.incubator.vector' to enable Vector API.
Résultats sauvegardés dans : results\run_bm25.txt

================ Running model: CLASSIC ================

Recherche avec modèle : classic
? 50 requêtes chargées depuis C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt
Résultats sauvegardés dans : results\run_classic.txt

================ Running model: LMDIRICHLET ================

Recherche avec modèle : lmdirichlet
? 50 requêtes chargées depuis C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt
Résultats sauvegardés dans : results\run_lmdirichlet.txt

================ Running model: LMJELINEK ================

Recherche avec modèle : lmjelinek
? 50 requêtes chargées depuis C:\Users\Admin\Downloads\ift6255_aut_2025\data\queries\topics.1-50.txt
Résultats sauvegardés dans : results\run_lmjelinek.txt


? Résumé des performances par modèle :

Modèle       MAP      MRR      P@5      P@10     Recall@10 F1@10    nDCG@10  R-Prec
------------------------------------------------------------------------------------
BM25         0,0527   0,1736   0,0600   0,0440   0,0526   0,0223   0,0821   0,0609
CLASSIC      0,0283   0,0926   0,0440   0,0320   0,0327   0,0159   0,0445   0,0410
LMDIRICHLET  0,0440   0,1361   0,0640   0,0460   0,0564   0,0249   0,0739   0,0379
LMJELINEK    0,0291   0,1019   0,0440   0,0320   0,0519   0,0203   0,0506   0,0258

| Modèle               | MAP        | MRR        | P@5        | P@10       | Recall@10  | F1@10      | nDCG@10    | R-Prec     | Interprétation synthétique                                                                                                                                                                |
| -------------------- | ---------- | ---------- | ---------- | ---------- | ---------- | ---------- | ---------- | ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **BM25**             | **0.0527** | **0.1736** | **0.0600** | **0.0440** | **0.0526** | **0.0223** | **0.0821** | **0.0609** | C’est le modèle le plus performant dans cette série. Il montre une meilleure précision et un meilleur classement des documents pertinents, bien qu’en général les scores restent faibles. |
| **CLASSIC (TF-IDF)** | 0.0283     | 0.0926     | 0.0440     | 0.0320     | 0.0327     | 0.0159     | 0.0445     | 0.0410     | Résultats modestes, cohérents avec une approche de pondération linéaire moins adaptée aux grandes collections de textes.                                                                  |
| **LMDIRICHLET**      | 0.0440     | 0.1361     | **0.0640** | **0.0460** | **0.0564** | **0.0249** | 0.0739     | 0.0379     | Bon compromis entre précision et rappel ; il rivalise avec BM25 sur certaines métriques locales (P@5, Recall@10).                                                                         |
| **LMJELINEK-MERCER** | 0.0291     | 0.1019     | 0.0440     | 0.0320     | 0.0519     | 0.0203     | 0.0506     | 0.0258     | Performances proches du modèle CLASSIC, mais légèrement meilleures sur le rappel. Moins efficace en classement global.                                                                    |

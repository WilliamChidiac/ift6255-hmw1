
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

import org.apache.lucene.analysis.Analyzer;
import org.apache.lucene.analysis.standard.StandardAnalyzer;
import org.apache.lucene.document.*;
import org.apache.lucene.index.*;
import org.apache.lucene.search.*;
import org.apache.lucene.search.similarities.*;
import org.apache.lucene.store.*;
import org.apache.lucene.queryparser.classic.QueryParser;
import org.apache.lucene.analysis.Analyzer;
import org.apache.lucene.analysis.TokenStream;
import org.apache.lucene.analysis.core.LowerCaseFilter;
import org.apache.lucene.analysis.core.StopFilter;
import org.apache.lucene.analysis.en.PorterStemFilter;
import org.apache.lucene.analysis.standard.StandardTokenizer;
import org.apache.lucene.document.StringField;
import org.apache.lucene.document.TextField;
import org.apache.lucene.index.DirectoryReader;
import org.apache.lucene.index.IndexWriter;
import org.apache.lucene.index.IndexWriterConfig;
import org.apache.lucene.queryparser.classic.QueryParser;
import org.apache.lucene.search.IndexSearcher;
import org.apache.lucene.search.ScoreDoc;
import org.apache.lucene.search.TopDocs;
import org.apache.lucene.search.similarities.BM25Similarity;
import org.apache.lucene.search.similarities.ClassicSimilarity;
import org.apache.lucene.search.similarities.LMDirichletSimilarity;
import org.apache.lucene.search.similarities.LMJelinekMercerSimilarity;
import org.apache.lucene.store.Directory;
import org.apache.lucene.store.FSDirectory;

public class LucenePur {

    private final Path indexPath;
    private final Path collectionPath;
    private final Path topicsPath;
    public Path resultPath;
    private final Path qrelsPath;
    private final int maxDocs;
    private final Analyzer analyzer;

    // --- Constructeur principal ---
    public LucenePur(Path indexPath, Path collectionPath, Path topicsPath, Path resultPath, int maxDocs, Path qrelsPath) {
        this.indexPath = indexPath;
        this.collectionPath = collectionPath;
        this.topicsPath = topicsPath;
        this.resultPath = resultPath;
        this.maxDocs = maxDocs;
        this.qrelsPath = qrelsPath;
        this.analyzer = new CustomEnglishAnalyzer();

    }

    // =====================
    // Custom Analyzer
    // =====================
    static class CustomEnglishAnalyzer extends Analyzer {

        @Override
        protected TokenStreamComponents createComponents(String fieldName) {
            StandardTokenizer tokenizer = new StandardTokenizer();
            TokenStream stream = new LowerCaseFilter(tokenizer);
            stream = new StopFilter(stream, StopFilter.makeStopSet(Arrays.asList(
                    "the", "a", "an", "of", "and", "to", "in")));
            stream = new PorterStemFilter(stream);
            return new TokenStreamComponents(tokenizer, stream);
        }
    }

    // --- Création de l'index ---
    public void createIndex() throws Exception {
        Directory dir = FSDirectory.open(indexPath);
        IndexWriterConfig config = new IndexWriterConfig(analyzer);
        config.setOpenMode(IndexWriterConfig.OpenMode.CREATE);
        config.setSimilarity(new BM25Similarity(0.9f, 0.4f));
        IndexWriter writer = new IndexWriter(dir, config);

        Files.walk(collectionPath)
                .filter(Files::isRegularFile)
                .forEach(filePath -> {
                    try {
                        String contentStr;
                        if (filePath.toString().endsWith(".gz")) {
                            try (GZIPInputStream gzip = new GZIPInputStream(Files.newInputStream(filePath))) {
                                contentStr = new String(gzip.readAllBytes(), java.nio.charset.StandardCharsets.ISO_8859_1);
                            }
                        } else {
                            contentStr = Files.readString(filePath, java.nio.charset.StandardCharsets.ISO_8859_1);
                        }

                        String[] docs = contentStr.split("(?i)<DOC>");
                        for (String d : docs) {
                            if (!d.contains("<DOCNO>")) {
                                continue;
                            }
                            String docno = d.replaceAll("(?s).*<DOCNO>\\s*(.*?)\\s*</DOCNO>.*", "$1").trim();
                            String text = d.contains("<TEXT>") ? d.replaceAll("(?s).*<TEXT>(.*?)</TEXT>.*", "$1").trim() : "";

                            Document doc = new Document();
                            doc.add(new StringField("docno", docno.toUpperCase(), Field.Store.YES));
                            doc.add(new TextField("contents", text, Field.Store.NO));
                            writer.addDocument(doc);
                        }
                    } catch (IOException e) {
                        System.err.println("Erreur lecture fichier : " + filePath + " (" + e.getMessage() + ")");
                    } catch (Exception e) {
                        System.err.println("Erreur inattendue sur fichier : " + filePath);
                        e.printStackTrace();
                    }
                });

        writer.close();
        System.out.println("Index créé avec succès dans : " + indexPath);
    }

    // --- Parsing des topics ---
    private Map<String, String> parseTopics(Path topicsFile) throws IOException {
        if (topicsFile == null || !Files.exists(topicsFile)) {
            System.out.println("⚠️ Aucun fichier de requêtes trouvé, skipping search phase.");
            return Collections.emptyMap();
        }

        Map<String, String> topics = new LinkedHashMap<>();
        List<String> lines = Files.readAllLines(topicsFile, StandardCharsets.UTF_8);
        String currentId = null;
        StringBuilder currentText = new StringBuilder();

        for (String line : lines) {
            line = line.trim();
            if (line.toLowerCase().startsWith("<num>")) {
                if (currentId != null) {
                    topics.put(currentId, currentText.toString().trim());
                    currentText.setLength(0);
                }
                currentId = line.replaceAll(".*?Number:\\s*(\\d+).*", "$1").trim();
            } else if (line.toLowerCase().startsWith("<title>")) {
                currentText.append(line.replace("<title>", "").trim()).append(" ");
            }
        }
        if (currentId != null) {
            topics.put(currentId, currentText.toString().trim());
        }

        System.out.println("✅ " + topics.size() + " requêtes chargées depuis " + topicsFile);
        return topics;
    }

    // --- Recherche pour un modèle ---
    public void search(String modelName) throws Exception {
        if (topicsPath == null || !Files.exists(topicsPath)) {
            System.out.println("⚠️ Aucun fichier de topics trouvé — recherche ignorée pour " + modelName);
            return;
        }

        System.out.println("Recherche avec modèle : " + modelName);
        Map<String, String> topics = parseTopics(topicsPath);

        Similarity similarity;
        switch (modelName.toLowerCase()) {
            case "classic" ->
                similarity = new ClassicSimilarity();
            case "lmdirichlet" ->
                similarity = new LMDirichletSimilarity();
            case "lmjelinek" ->
                similarity = new LMJelinekMercerSimilarity(0.7f);
            default ->
                similarity = new BM25Similarity();
        }

        Analyzer analyzer = new StandardAnalyzer();
        try (Directory dir = FSDirectory.open(indexPath); IndexReader reader = DirectoryReader.open(dir)) {

            IndexSearcher searcher = new IndexSearcher(reader);
            searcher.setSimilarity(similarity);

            try (BufferedWriter writer = Files.newBufferedWriter(resultPath, StandardCharsets.UTF_8)) {
                QueryParser parser = new QueryParser("contents", analyzer);

                for (Map.Entry<String, String> entry : topics.entrySet()) {
                    String topicId = entry.getKey();
                    String queryText = entry.getValue();
                    Query query = parser.parse(QueryParser.escape(queryText));

                    TopDocs results = searcher.search(query, maxDocs);
                    ScoreDoc[] hits = results.scoreDocs;

                    for (int i = 0; i < hits.length; i++) {
                        Document doc = searcher.storedFields().document(hits[i].doc);  // ✅ ici
                        String docId = doc.get("docno");
                        writer.write(String.format(Locale.ROOT,
                                "%s Q0 %s %d %.6f %s%n",
                                topicId, docId, i + 1, hits[i].score, modelName));
                    }
                }
            }

            System.out.println("Résultats sauvegardés dans : " + resultPath);
        }
    }

    // --- Évaluation interne (MAP, MRR, nDCG, etc.) ---
    private static Map<String, Double> evaluateInternal(Path qrelsPath, Path runFile) throws IOException {
        // --- Lecture des qrels ---
        Map<String, Map<String, Integer>> qrels = new HashMap<>();
        Files.lines(qrelsPath).forEach(line -> {
            String[] parts = line.trim().split("\\s+");
            if (parts.length >= 4) {
                String qid = parts[0].replaceFirst("^0+", ""); // normalise topic ID
                String docId = parts[2].trim().toUpperCase();   // normalise doc ID
                int rel = Integer.parseInt(parts[3]);
                qrels.computeIfAbsent(qid, k -> new HashMap<>()).put(docId, rel);
            }
        });

        // --- Lecture du run file ---
        Map<String, List<String>> runs = new HashMap<>();
        Files.lines(runFile).forEach(line -> {
            String[] parts = line.trim().split("\\s+");
            if (parts.length >= 3) {
                String qid = parts[0].replaceFirst("^0+", "");   // normalise topic ID
                String docId = parts[2].trim().toUpperCase();    // normalise doc ID
                runs.computeIfAbsent(qid, k -> new ArrayList<>()).add(docId);
            }
        });

        double totalMAP = 0, totalMRR = 0, totalP5 = 0, totalP10 = 0;
        double totalRecall10 = 0, totalF1 = 0, totalNDCG10 = 0, totalRPrec = 0;
        int numQueries = qrels.size();

        for (String qid : qrels.keySet()) {
            List<String> retrieved = runs.getOrDefault(qid, Collections.emptyList());
            Map<String, Integer> rels = qrels.get(qid);
            if (rels == null || rels.isEmpty()) {
                continue;
            }

            double relevant = rels.values().stream().filter(v -> v > 0).count();
            double retrievedRelevant = 0, precisionSum = 0, rr = 0;
            double[] gains = new double[10];
            double dcg = 0, idcg = 0;

            List<Integer> idealGains = rels.values().stream()
                    .sorted(Comparator.reverseOrder())
                    .limit(10)
                    .toList();

            for (int i = 0; i < idealGains.size(); i++) {
                idcg += (Math.pow(2, idealGains.get(i)) - 1) / (Math.log(i + 2) / Math.log(2));
            }

            for (int i = 0; i < retrieved.size(); i++) {
                String doc = retrieved.get(i);
                int rel = rels.getOrDefault(doc, 0);
                if (rel > 0) {
                    retrievedRelevant++;
                    precisionSum += retrievedRelevant / (i + 1);
                    if (rr == 0) {
                        rr = 1.0 / (i + 1);
                    }
                }
                if (i < 10) {
                    gains[i] = rel;
                }
            }

            for (int i = 0; i < 10 && i < gains.length; i++) {
                dcg += (Math.pow(2, gains[i]) - 1) / (Math.log(i + 2) / Math.log(2));
            }

            double map = relevant == 0 ? 0 : precisionSum / relevant;
            double mrr = rr;
            double p5 = precisionAtK(retrieved, rels, 5);
            double p10 = precisionAtK(retrieved, rels, 10);
            double recall10 = recallAtK(retrieved, rels, 10);
            double f1 = (p10 + recall10 == 0) ? 0 : 2 * p10 * recall10 / (p10 + recall10);
            double ndcg10 = (idcg == 0) ? 0 : dcg / idcg;
            double rprec = (relevant == 0) ? 0 : precisionAtK(retrieved, rels, (int) relevant);

            totalMAP += map;
            totalMRR += mrr;
            totalP5 += p5;
            totalP10 += p10;
            totalRecall10 += recall10;
            totalF1 += f1;
            totalNDCG10 += ndcg10;
            totalRPrec += rprec;
        }

        Map<String, Double> metrics = new LinkedHashMap<>();
        metrics.put("MAP", totalMAP / numQueries);
        metrics.put("MRR", totalMRR / numQueries);
        metrics.put("P@5", totalP5 / numQueries);
        metrics.put("P@10", totalP10 / numQueries);
        metrics.put("Recall@10", totalRecall10 / numQueries);
        metrics.put("F1@10", totalF1 / numQueries);
        metrics.put("nDCG@10", totalNDCG10 / numQueries);
        metrics.put("R-Prec", totalRPrec / numQueries);

        return metrics;
    }

    private static double precisionAtK(List<String> retrieved, Map<String, Integer> qrels, int k) {
        if (retrieved.isEmpty()) {
            return 0;
        }
        int relCount = 0;
        for (int i = 0; i < Math.min(k, retrieved.size()); i++) {
            if (qrels.getOrDefault(retrieved.get(i), 0) > 0) {
                relCount++;
            }
        }
        return relCount / (double) k;
    }

    private static double recallAtK(List<String> retrieved, Map<String, Integer> qrels, int k) {
        long relTotal = qrels.values().stream().filter(v -> v > 0).count();
        if (relTotal == 0) {
            return 0;
        }
        int relCount = 0;
        for (int i = 0; i < Math.min(k, retrieved.size()); i++) {
            if (qrels.getOrDefault(retrieved.get(i), 0) > 0) {
                relCount++;
            }
        }
        return relCount / (double) relTotal;
    }

    // --- Exécution principale ---
    public static void main(String[] args) throws Exception {
        if (args.length < 3) {
            System.out.println("Usage: java LucenePur <indexPath> <collectionPath> <topicsPath> [<qrelsPath> <maxDocs>]");
            return;
        }

        Path indexPath = Paths.get(args[0]);
        Path collectionPath = Paths.get(args[1]);
        Path topicsPath = args[2].isEmpty() ? null : Paths.get(args[2]);
        Path qrelsPath = args.length >= 4 && !args[3].isEmpty() ? Paths.get(args[3]) : null;
        int maxDocs = args.length >= 5 ? Integer.parseInt(args[4]) : 1000;

        System.out.println("➡️ Index: " + indexPath.toAbsolutePath());
        System.out.println("➡️ Collection: " + collectionPath.toAbsolutePath());
        System.out.println("➡️ Topics: " + (topicsPath != null ? topicsPath.toAbsolutePath() : "N/A"));
        System.out.println("➡️ Qrels: " + (qrelsPath != null ? qrelsPath.toAbsolutePath() : "N/A"));

        LucenePur engine = new LucenePur(indexPath, collectionPath, topicsPath, null, maxDocs, qrelsPath);

        if (!Files.exists(indexPath) || Objects.requireNonNull(indexPath.toFile().list()).length == 0) {
            engine.createIndex();
        } else {
            System.out.println("Index déjà existant : " + indexPath);

            Path resultsDir = Paths.get("results");
            Files.createDirectories(resultsDir);

            String[] models = {"bm25", "classic", "lmdirichlet", "lmjelinek"};
            Map<String, Map<String, Double>> allMetrics = new LinkedHashMap<>();

            for (String model : models) {
                System.out.println("\n================ Running model: " + model.toUpperCase() + " ================\n");
                Path resultFile = resultsDir.resolve("run_" + model + ".txt");
                engine.resultPath = resultFile;

                engine.search(model);

                if (qrelsPath != null) {
                    Map<String, Double> internalMetrics = evaluateInternal(qrelsPath, resultFile);
                    allMetrics.put(model, internalMetrics);
                } else {
                    allMetrics.put(model, new HashMap<>());
                }
            }

            System.out.println("\n\n📊 Résumé des performances par modèle :\n");
            System.out.printf("%-12s %-8s %-8s %-8s %-8s %-8s %-8s %-8s %-8s%n",
                    "Modèle", "MAP", "MRR", "P@5", "P@10", "Recall@10", "F1@10", "nDCG@10", "R-Prec");
            System.out.println("------------------------------------------------------------------------------------");

            for (String model : models) {
                Map<String, Double> m = allMetrics.get(model);
                System.out.printf("%-12s %-8.4f %-8.4f %-8.4f %-8.4f %-8.4f %-8.4f %-8.4f %-8.4f%n",
                        model.toUpperCase(),
                        m.getOrDefault("MAP", 0.0),
                        m.getOrDefault("MRR", 0.0),
                        m.getOrDefault("P@5", 0.0),
                        m.getOrDefault("P@10", 0.0),
                        m.getOrDefault("Recall@10", 0.0),
                        m.getOrDefault("F1@10", 0.0),
                        m.getOrDefault("nDCG@10", 0.0),
                        m.getOrDefault("R-Prec", 0.0));
            }
        }
    }

}

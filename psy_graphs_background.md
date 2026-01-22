# **Structural and Semantic Graph Analysis in Computational Psychiatry: A Comprehensive Review of Knowledge Graph Applications for Clinical Interview and Speech Data**

## **1\. Introduction: The Topological Turn in Psychiatric Philology**

The quantification of mental states through language has historically served as a foundational challenge in psychiatry. Since the early descriptions of "loosening of associations" in schizophrenia by Bleuler and the "flight of ideas" in mania described by Kraepelin, clinicians have recognized that the *structure* of patient speech—the way thoughts are chained, looped, or fragmented—is as pathognomonic as the content itself. However, for much of the 20th century, these observations remained qualitative, relying on the subjective expertise of the clinician to identify "pressured speech" or "poverty of content." The advent of Natural Language Processing (NLP) promised objectivity, yet traditional "bag-of-words" models and early deep learning approaches often discarded the very structural information crucial to diagnosis, flattening complex narratives into statistical word counts or opaque vector embeddings.

In recent years, a paradigm shift has occurred toward graph-theoretical approaches. This "topological turn" posits that mental disorders manifest as distinct structural aberrations in the network organization of language. By modeling speech not as a linear stream but as a complex network—where words or concepts are nodes and their temporal or semantic relationships are edges—researchers can mathematically quantify cognitive phenotypes. This report provides an exhaustive analysis of the application of **Knowledge Graphs (KGs)** and **Speech Graphs** to clinical interviews and speech data.

The field is currently bifurcated into two sophisticated methodologies. The first, **Structural Speech Graph Analysis**, treats the word trajectory as a direct proxy for the thought trajectory, measuring topological features like recurrence, connectivity, and fragmentation to diagnose conditions such as schizophrenia and bipolar disorder.1 The second, **Semantic Knowledge Graph Analysis**, integrates patient speech with massive biomedical ontologies (e.g., UMLS, SNOMED CT, MFOEM) to ground natural language in established medical facts, enabling "neuro-symbolic" AI systems that can reason about symptoms, comorbidities, and causal pathways with reduced hallucination risks.4

As the field matures, these distinct approaches are converging. The integration of Large Language Models (LLMs) with structured Knowledge Graphs offers a solution to the "black box" problem of AI in medicine, providing interpretable, traceable, and biologically grounded diagnostic systems. This report delineates the theoretical foundations, methodological pipelines, clinical applications, and ethical frontiers of this rapidly evolving domain.

## ---

**2\. Theoretical Foundations: Graph Topology as Cognitive Mapping**

To understand how graph theory elucidates mental health, one must distinguish between the two primary modes of graph construction used in the literature: the *Structural* (syntactic/temporal) and the *Semantic* (conceptual/ontological). Both rely on the mathematical formalism of a graph ![][image1], where ![][image2] is a set of vertices (nodes) and ![][image3] is a set of edges (links), but their implications for cognitive modeling differ profoundly.

### **2.1 Structural Speech Graphs: The Shape of Thought**

Structural speech graphs are grounded in the hypothesis that the temporal sequence of speech reflects the underlying organization of working memory and executive function. In this framework, developed extensively by researchers using the **SpeechGraphs** software 7, a transcript is converted into a directed graph where each unique word (or lemma) is a node, and a directed edge is established between sequentially spoken words (![][image4]).

This approach is "naive" in that it does not inherently require understanding the meaning of the words; rather, it analyzes the *topology* of the utterance. The theoretical underpinning suggests that specific graph topologies map to specific cognitive dysfunctions:

* **Schizophrenic Fragmentation:** The "disconnection hypothesis" of schizophrenia suggests a failure in the functional integration of brain networks. In speech, this manifests as a graph with low global connectivity. The patient fails to return to previous nodes (concepts), resulting in a linear, chain-like structure or a graph broken into multiple small, disconnected components. The **Largest Connected Component (LCC)** becomes a proxy for the global coherence of the narrative.8  
* **Manic Recurrence:** Conversely, mania involves hyper-connectivity. The "flight of ideas" is not random but recursive; patients rapidly traverse topics but circle back, creating graphs with high density and numerous loops. This is mathematically captured by **Recurrence Rates** (![][image5], ![][image6]—loops of 2 or 3 nodes) and the **Largest Strongly Connected Component (LSC)**.3

Table 1 summarizes the theoretical mapping between graph metrics and cognitive phenomenology.

| Graph Metric | Mathematical Definition | Cognitive Interpretation | Pathological Indication |
| :---- | :---- | :---- | :---- |
| **Nodes (![][image7])** | Count of unique vertices | Vocabulary richness / Lexical diversity | Low ![][image7] in Dementia (poverty of speech) |
| **Edges (![][image3])** | Count of directed links | Verbosity / Syntactic complexity | High ![][image3] in Mania (pressured speech) |
| **LCC (Largest Connected Component)** | Nodes in the maximal subgraph where path exists between any pair | Global Coherence / Narrative maintenance | **Low in Schizophrenia** (fragmentation) |
| **LSC (Largest Strongly Connected Component)** | Nodes in maximal subgraph where mutual paths exist (![][image8] and ![][image9]) | Perseveration / Recursive thinking | **High in Mania** (looping thoughts) |
| **Density** | **![][image10]** | Repetitiveness / Information compactness | High in early Alzheimer's (reliance on pronouns/generic verbs) |
| **Average Shortest Path (ASP)** | Mean length of shortest path between all node pairs | Network Efficiency / Speed of association | Low in Mania (rapid association); High in Schizophrenia |
| **Modularity** | Strength of division into clusters | Semantic compartmentalization | High in healthy speech (organized topics); Low in disordered speech |

Sources: 2

### **2.2 Semantic Knowledge Graphs: Grounding Language in Reality**

While structural graphs map the *syntax* of thought, Semantic Knowledge Graphs (SKGs) map the *content* to a reliable external reality. A patient stating "I hear voices" and another stating "I have auditory hallucinations" produce different structural graphs but map to the same node in a semantic KG.

The theoretical basis here is **Knowledge-Infused Learning (K-IL)**. In standard deep learning, a model learns patterns from data alone. In K-IL, the model is "infused" with structured knowledge from biomedical ontologies like the **Unified Medical Language System (UMLS)** or **SNOMED CT**. This allows the system to perform reasoning that extends beyond the explicit text.5

* **Example of Semantic Reasoning:** A patient transcript mentions "sleeping all day" and "eating too much." A structural graph sees only words. A Semantic KG links these to Hypersomnia and Hyperphagia. It then queries the external ontology to find that both are children of Atypical Depression Symptoms. The system thus infers a specific subtype of depression, a deduction impossible with structural analysis alone.13

### **2.3 The Neuro-Symbolic Convergence**

The most advanced theoretical framework currently is **Neuro-Symbolic AI**, which attempts to marry the flexibility of neural networks (LLMs) with the logic of symbolic graphs. In this model, the "System 1" (intuitive, fast) processing is handled by the LLM, which parses the messy, unstructured speech of a clinical interview. The "System 2" (logical, slow) processing is handled by the Knowledge Graph, which validates the LLM's extractions against hard medical constraints (e.g., "Males cannot be diagnosed with postpartum depression").6 This dual-process theory mimics human clinical reasoning, where a doctor uses intuition to gather cues but relies on formal medical knowledge to finalize a diagnosis.

## ---

**3\. Methodological Pipelines: Constructing the Digital Mind**

The translation of a raw clinical interview into a computable graph involves a sophisticated pipeline of signal processing, linguistic normalization, and topological construction.

### **3.1 Structural Graph Construction Pipelines**

The standard methodology for generating structural speech graphs, as implemented in tools like **SpeechGraphs** and verified in studies on psychosis and dementia, follows a strict protocol to ensure reproducibility.2

1. **Transcriptions and Segmentation:**  
   * Audio recordings from interviews (e.g., Thematic Apperception Tests, dream reports, or standard clinical interviews like the PANSS) are transcribed.  
   * **Filtering:** Interjections (e.g., "uh," "um") are often retained in psychiatric analysis as they signal cognitive loading or hesitation, whereas they might be removed in standard NLP tasks.  
   * **Windowing:** Because graph metrics like LCC are sensitive to word count (a longer speech naturally has more chance to connect), the analysis uses a **Moving Window** approach (e.g., 30 words with a 1-word step). This generates a time-series of graph metrics, allowing researchers to observe the *fluctuation* of coherence over time.16  
2. **Lemmatization vs. Exact Matching:**  
   * **Exact Matching:** "Run" and "running" are treated as distinct nodes. This preserves strict syntactic structure.  
   * **Lemmatization:** Words are reduced to their canonical roots. This increases graph connectivity and focuses on semantic recurrence. Studies in Alzheimer's often use lemmatization to detect the "poverty of content" where patients rely on a small set of root verbs.12  
3. **Graph Attributes Calculation:**  
   * The adjacency matrix ![][image11] is constructed where ![][image12] if word ![][image13] follows word ![][image14].  
   * **Spectral Analysis:** Advanced pipelines go beyond simple metrics to calculate the eigenvalues of the Graph Laplacian, providing a "spectral signature" of the speech that captures global topological properties invisible to simple counts.16

### **3.2 Semantic Knowledge Graph Construction Pipelines**

Building a Semantic KG requires bridging the gap between unstructured patient narratives and rigid medical ontologies.

1. **Entity Extraction and Normalization:**  
   * **Named Entity Recognition (NER):** Specialized models (e.g., BioBERT, ClinicalBERT) identify spans of text referring to medical concepts.  
   * **Entity Linking:** These spans are mapped to **Concept Unique Identifiers (CUIs)** in the UMLS. For instance, "feeling down," "sadness," and "depressed mood" are all mapped to C0011581. This normalization is critical for data sparsity reduction.17  
2. **Relation Extraction via LLMs:**  
   * Traditionally done with rule-based systems like **SemRep** 19, the field is moving toward **Zero-Shot Relation Extraction** using LLMs.  
   * **Prompt Engineering:** An LLM is prompted with a schema (e.g., (Subject, Predicate, Object)). The model parses the interview: "I stopped taking my meds because they made me dizzy." ![][image15] (Patient, Discontinued, Medication), (Medication, Caused, Dizziness).  
   * **REBEL Framework:** Some pipelines use **REBEL** (Relation Extraction By End-to-end Language generation), a sequence-to-sequence model trained to output triples directly from text, bypassing the need for separate NER and linking steps.20  
3. **Graph Enrichment (The "Knowledge Hop"):**  
   * The patient-specific graph is sparse. To enable reasoning, it is enriched by retrieving "1-hop" or "2-hop" neighborhoods from a massive background KG (like **MDepressionKG** or **UMLS**).  
   * If the patient graph contains Dizziness, the system pulls in the subgraph: (Dizziness, IsSideEffectOf, SSRIs). This external knowledge allows the system to hypothesize that the patient might be on SSRIs even if not explicitly stated.1  
4. **Graph Embedding:**  
   * To feed this symbolic graph into a neural network classifier, it must be vectorized. Techniques like **node2vec**, **TransE**, or **RotatE** map nodes and edges into high-dimensional vector spaces, preserving the semantic distances (e.g., Depression is closer to Anxiety than to Hypertension in vector space).1

### **3.3 The SEGA Pipeline: A Case Study in Hybrid Construction**

A notable example of a specialized pipeline is the **Structural Element Graph (SEGA)** used for depression detection in the DAIC-WOZ dataset.22

* **Nodes:** Represent multi-modal elements: Questions (![][image16]), Answer Transcripts (![][image17]), Audio features (![][image11]), and Video frames (![][image2]).  
* **Structure:** A Directed Acyclic Graph (DAG) is built where information flows from the Question node ![][image15] Answer node ![][image15] Modality nodes.  
* **Learning:** A Graph Attention Network (GAT) learns the weights of these edges. If the video node (facial expression) contradicts the text node (saying "I'm fine"), the GAT can assign higher attention weight to the video node, effectively learning to "trust" non-verbal cues over verbal ones. This demonstrates the power of graphs to integrate multi-modal clinical data.

## ---

**4\. Clinical Applications: Graph Signatures of Psychopathology**

The application of these pipelines has revealed that mental disorders have distinct "graph signatures." These signatures provide objective, quantifiable biomarkers that complement subjective clinical assessments.

### **4.1 Schizophrenia: The Disconnected Network**

Schizophrenia (SZ) has been the primary testbed for structural speech graph analysis. The core finding across multiple studies is that SZ speech exhibits a measurable **topological disconnectivity**.

* **Prediction of Psychosis Onset:** In a landmark study by Mota et al., speech graphs were generated from interviews with high-risk youths. The metric of **speech connectedness** (LCC) predicted the conversion to psychosis 6 months later with an accuracy that outperformed standard psychometric scales (AUC up to 0.88).3 The graph analysis detected subtle fragmentation in thought processes before they became clinically obvious.  
* **Differentiation from Mania:** Clinically, a patient talking rapidly and jumping topics might appear Manic or Schizophrenic. Structural graphs distinguish these definitively.  
  * **Mania:** High verbosity \+ **High Connectivity** (LSC, LCC) \+ High Recurrence (L2/L3). The graph is a "hairball" of interconnected loops.  
  * **Schizophrenia:** Low/Normal verbosity \+ **Low Connectivity** (Fragmented LCC). The graph is a collection of broken chains.2  
* **Semantic Poverty:** Beyond structure, semantic network analysis reveals that SZ patients have "smaller" semantic worlds. In semantic fluency tasks (naming animals), SZ patients produce graphs with lower **modularity** and fewer clusters, indicating a breakdown in the categorical organization of semantic memory.2

### **4.2 Bipolar Disorder: The Recursive Graph**

Bipolar Disorder, particularly during the manic phase, is characterized by the "flight of ideas." Graph analysis reveals that this flight is not random but **recursive**.

* **Recurrence Quantification:** Manic speech graphs show statistically significant elevations in **L2 and L3 loops** compared to healthy controls and SZ patients. This quantifies the clinical observation of "circumstantiality"—the patient digresses but eventually circles back to the original point.3  
* **Graph Density:** Manic graphs are denser. The ratio of edges to nodes is higher, reflecting the pressured speech where connections between concepts are forged rapidly and promiscuously. This density allows classifiers to distinguish mania from healthy high-verbosity speech with \>93% sensitivity.3

### **4.3 Depression: The Rigid and Rumination Graph**

Depression (MDD) does not typically present with the structural fragmentation of SZ or the recurrence of Mania. Instead, its signature is found in **semantic rigidity** and **reduced variability**.

* **Semantic Variability (SV):** Studies analyzing the temporal evolution of semantic graphs in MDD patients show significantly reduced SV. The semantic distance between sequential words is low, reflecting a cognitive state "stuck" in a narrow thematic range (usually negative).24  
* **Centrality of Negative Affect:** In Semantic KGs constructed from suicide notes or depressed speech (e.g., DAIC-WOZ), nodes related to "Self" ("I," "My") and "Negative Affect" ("Sad," "Lonely") show disproportionately high **Closeness Centrality**. The network effectively collapses around the self and suffering.26  
* **The SEGA Findings:** Using the Structural Element Graph on clinical interviews, researchers achieved state-of-the-art depression detection. The model learned that in depressed patients, the *connection* between the "Question" node and the "Answer" node often exhibited higher latency or lower semantic relevance, quantifying the "psychomotor retardation" and cognitive delay characteristic of MDD.22

### **4.4 Alzheimer’s Disease: The Degrading Semantic Web**

In neurodegenerative disorders like Alzheimer's (AD) and Parkinson's (PD), the graph analysis tracks the physical erosion of semantic memory.

* **Loss of Small-Worldness:** Healthy semantic networks exhibit "small-world" properties—clusters of related concepts (e.g., "farm animals") connected by short paths to other clusters. In AD, this topology breaks down. The **Average Shortest Path (ASP)** increases, and the **Clustering Coefficient** decreases. The network becomes random, reflecting the loss of categorical organization.11  
* **Hyperpriming and Merging:** Early AD is characterized by "hyperpriming," where the distinction between related concepts blurs (e.g., "dog" and "wolf"). In the semantic graph, this appears as the merging of distinct nodes or the creation of spurious edges between semantically distant concepts, leading to a "noisier" graph structure.28  
* **Graph Density Paradox:** Paradoxically, speech graphs in AD can become *denser* than controls. This is due to a reduced vocabulary (lower ![][image7]) and the overuse of generic pronouns ("it," "thing"). With fewer nodes available, the edges are forced to connect the same few nodes repeatedly, artificially inflating density.12

## ---

**5\. Neuro-Symbolic Architecture: LLMs and KGs**

The integration of Generative AI (LLMs) with KGs addresses a critical flaw in previous computational psychiatry methods: the lack of "common sense" and clinical reasoning.

### **5.1 The DR.KNOWS System**

A prime example of this architecture is the **DR.KNOWS (Diagnostic Reasoning Knowledge Graph System)**.5 This system represents the state-of-the-art in automated diagnostic reasoning.

* **Input:** Structured clinical notes (SOAP format) or interview transcripts.  
* **Mechanism:**  
  1. **Extraction:** Identifying clinical entities in the text.  
  2. **Subgraph Retrieval:** Pulling a "1-hop" subgraph for each entity from the UMLS (Unified Medical Language System).  
  3. **Path Reasoning:** The model identifies "knowledge paths" that connect patient symptoms to potential diagnoses (e.g., Patient \-\> "Chest Pain" \-\> (Symptom Of) \-\> "Panic Attack").  
  4. **Ranking:** An attention mechanism ranks these paths based on relevance to the current context.  
  5. **Generation:** An LLM (ChatGPT/T5) uses these ranked paths as a "prompt" to generate the assessment and plan.  
* **Impact:** This "grounding" of the LLM in the KG reduces hallucinations. The system cannot invent a diagnosis; it must find a valid path in the UMLS graph to support its conclusion.

### **5.2 Hallucination Mitigation via Graph Constraints**

One of the most significant risks of using LLMs in mental health is "hallucination"—the generation of plausible but false medical facts. KGs serve as a constraint layer.

* **Fact Verification:** When an LLM generates a statement like "The patient's mania indicates major depression," the KG acts as a verifier. It checks the relation (Mania, IndicationOf, MajorDepression) in the ontology. Finding no such edge (or finding a Negative edge), the system flags the hallucination and corrects it to Bipolar Disorder.31  
* **RAG Implementation:** By using Retrieval Augmented Generation (RAG), the LLM generates answers *only* based on information retrieved from the KG. For a query about a patient's medication history, the system queries the KG subgraph for that patient rather than relying on the LLM's internal weights, ensuring data accuracy.33

## ---

**6\. Ontological Infrastructure: The Semantics of Mental Health**

The power of any Semantic KG depends on the quality of its underlying ontology. In mental health, standard medical ontologies often fall short, necessitating specialized frameworks.

### **6.1 MFOEM: The Emotion Ontology**

Standard ontologies like SNOMED CT treat "Sadness" as a clinical finding. However, in psychotherapy, the distinction between "Sadness" as a transient *state* and "Depressive Mood" as a persistent *disposition* is vital.

* **MFOEM Structure:** The **Mental Functioning Ontology (MFOEM)** provides this granularity. It distinguishes between:  
  * **Emotion Process:** A short-term event (e.g., a burst of anger).  
  * **Emotion Disposition:** A latent tendency (e.g., trait anger).  
  * **Subjective Feeling:** The conscious experience of the emotion.  
* **Application:** A KG using MFOEM can track a patient's progress by distinguishing between a reduction in *Emotion Processes* (fewer angry outbursts) vs. a change in *Disposition* (becoming less irascible), a nuance lost in simpler systems.35

### **6.2 The Mental Functioning Ontology (MF)**

The **MF** ontology extends this to cognitive processes. It provides a hierarchical structure for mental processes like "Perception," "Belief," and "Memory." This is crucial for modeling conditions like Schizophrenia, where the pathology lies in the structure of belief (Delusion) or perception (Hallucination). KGs built on MF can model the logical inconsistencies in a patient's belief network.37

### **6.3 Human Behaviour Ontology (HBO)**

For analyzing video or behavioral data alongside speech, the **HBO** provides a controlled vocabulary for observable behaviors (e.g., "Pacing," "Avoidance"). Integrating HBO into the KG allows for multi-modal reasoning: verifying if the patient's speech ("I am calm") aligns with their behavior (HBO: Agitated Motor Activity).38

## ---

**7\. Data Landscapes and Tooling**

### **7.1 Benchmark Datasets**

Progress in this field is driven by a few high-quality, annotated datasets.

* **DAIC-WOZ (Distress Analysis Interview Corpus):** The gold standard for depression detection. Contains 189 interviews with an automated avatar ("Ellie"). Crucially, it provides multimodal data (audio, video, text) and PHQ-8 clinical scores. It enables the testing of graph models against "ground truth" clinical severity.22  
* **MDepressionKG:** A specialized KG resource that integrates knowledge about depression, metabolism, and gut microbiota. It is used not for training speech models directly, but for *enriching* them with biological context (e.g., linking speech about "appetite loss" to metabolic pathways).1  
* **ADHD-KG:** A domain-specific KG for Attention Deficit Hyperactivity Disorder, aggregating data from clinical trials, drug side effects, and literature. It supports reasoning about medication management in ADHD patients.41

### **7.2 The Tooling Ecosystem**

* **SpeechGraphs:** The primary tool for structural analysis. It calculates LCC, LSC, and recurrence rates. It is open-source and widely used in the "pathology of speech" community.7  
* **Neo4j & GraphDataScience:** The industry standard for storing Semantic KGs. It supports graph algorithms (PageRank, Louvain Modularity) used to analyze the centrality of symptoms in patient networks.43  
* **SemRep & REBEL:** Tools for relation extraction. SemRep is rule-based and maps to UMLS; REBEL is a deep learning model for end-to-end triple generation.19

## ---

**8\. Ethical Frontiers and Technical Challenges**

### **8.1 Privacy in the Age of Graph AI**

Mental health data is uniquely sensitive. Storing patient interviews in a Knowledge Graph creates a persistent, queryable record of their most intimate thoughts.

* **Graph Re-identification:** Graphs are notoriously hard to anonymize. Even if names are removed, the unique *structure* of a patient's social or semantic network can act as a fingerprint.  
* **Solutions:**  
  * **Differential Privacy (DP):** Adding noise to the graph edges so that statistical queries (e.g., "Average depression score") are accurate, but individual links cannot be verified.45  
  * **Federated Learning:** Training graph models on patient devices without uploading the raw graph to a central server. The model aggregates "weight updates" rather than patient data.45

### **8.2 Bias in Ontologies**

KGs are not neutral; they encode the biases of their creators.

* **Diagnostic Bias:** If the underlying ontology (e.g., historical versions of ICD) encodes gendered biases regarding Hysteria or Personality Disorders, the AI reasoning system will propagate this bias.  
* **Cultural Bias:** Most ontologies (SNOMED, MFOEM) are Western-centric. They may fail to capture non-Western idioms of distress (e.g., somatic expressions of depression common in some Asian cultures). A speech graph analysis of such patients might misclassify their somatic complaints as physical illness rather than mental distress due to ontological mismatch.46

### **8.3 Data Sparsity and the "Cold Start"**

Unlike recommender systems (Netflix/Amazon) that have billions of interactions, mental health KGs are sparse. A single clinical interview yields a relatively small graph.

* **Impact:** Structural metrics (LCC) can be unstable in short interviews.  
* **Solution:** **Transfer Learning**. Models are pre-trained on massive general-domain KGs (ConceptNet, Wikipedia) to learn general semantic structures, then fine-tuned on the sparse clinical data.47

## ---

**9\. Conclusion**

The application of graph theory to mental health constitutes a maturation of the field of computational psychiatry. We have moved from the "bag-of-words" era—which could tell us *what* a patient mentioned—to the "graph-of-thoughts" era, which can tell us *how* they are thinking.

The evidence is robust: **Structural Speech Graphs** provide a window into the disorganized topology of schizophrenia and the recursive topology of mania, offering biomarkers that predict psychosis onset months in advance. **Semantic Knowledge Graphs** provide the cognitive map, allowing AI systems to reason about the content of delusions, the rigidity of depression, and the erosion of memory in dementia with clinical validity.

The future lies in the **Neuro-Symbolic** synthesis. By grounding the generative power of Large Language Models in the rigorous, factual structure of Knowledge Graphs, we are approaching a generation of AI tools that are not only accurate but **explainable**. They will not just output a probability of depression; they will trace the path of reasoning through the patient's own semantic network, providing clinicians with a transparent, actionable, and biologically grounded "second opinion." This transition from correlation to reasoning, facilitated by graph theory, is the critical step toward a truly precision psychiatry.

## ---

**10\. Appendix: Detailed Metric Definitions and Clinical Correlates**

### **10.1 Structural Graph Metrics in Psychopathology**

| Metric | Definition | Clinical Relevance (Schizophrenia) | Clinical Relevance (Mania) | Clinical Relevance (Dementia) |
| :---- | :---- | :---- | :---- | :---- |
| **Nodes (![][image7])** | Total unique words used. | **Low** (Poverty of speech) | **Normal/High** | **Low** (Vocabulary loss) |
| **Edges (![][image3])** | Total transitions between words. | **Low** | **High** (Pressured speech) | **Low** |
| **LCC** | Size of the largest connected component. | **Very Low** (Fragmented speech) | **High** (Coherent but rapid) | **Decreasing** (Fragmentation) |
| **LSC** | Size of the largest strongly connected component. | **Low** | **High** (Flight of ideas with return) | **Low** |
| **Loop-3 (L3)** | Number of 3-node cycles (![][image18]). | **Low** | **High** (Recursive digression) | **Low** |
| **Density** | **![][image19]** | **Low** (Sparse connections) | **High** (Rich connections) | **High** (Repetitive use of few words) |

### **10.2 Semantic Graph Metrics**

| Metric | Definition | Clinical Relevance (Depression) | Clinical Relevance (Anxiety) |
| :---- | :---- | :---- | :---- |
| **Semantic Variability (SV)** | Variance in semantic distance between sequential words. | **Low** (Fixation on limited themes). | Variable. |
| **Closeness Centrality** | Average distance from a node to all others. | High for "Self" and "Negative" nodes. | High for "Fear" and "Future" nodes. |
| **Modularity** | Strength of division into semantic clusters. | **Low** (Rumination blurs distinctions). | **Low** (Worry generalizes across topics). |
| **Small-Worldness** | Ratio of Clustering Coeff to Path Length (![][image20]). | **Altered** (Inefficient semantic search). | **Altered** (Hyper-connected fear network). |

Table data synthesized from.2

#### **Works cited**

1. Knowledge graphs in psychiatric research: Potential applications ..., accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC11787922/](https://pmc.ncbi.nlm.nih.gov/articles/PMC11787922/)  
2. Graph Analysis of Verbal Fluency Tests in Schizophrenia ... \- MDPI, accessed January 22, 2026, [https://www.mdpi.com/2076-3425/12/2/166](https://www.mdpi.com/2076-3425/12/2/166)  
3. Speech Graphs Provide a Quantitative Measure of Thought Disorder ..., accessed January 22, 2026, [https://www.researchgate.net/publication/224050257\_Speech\_Graphs\_Provide\_a\_Quantitative\_Measure\_of\_Thought\_Disorder\_in\_Psychosis](https://www.researchgate.net/publication/224050257_Speech_Graphs_Provide_a_Quantitative_Measure_of_Thought_Disorder_in_Psychosis)  
4. Patient-centric knowledge graphs: a survey of current methods ..., accessed January 22, 2026, [https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2024.1388479/full](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2024.1388479/full)  
5. Leveraging Medical Knowledge Graphs Into Large Language ... \- NIH, accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC11894347/](https://pmc.ncbi.nlm.nih.gov/articles/PMC11894347/)  
6. Clinical Knowledge Graph Construction and Evaluation with Multi ..., accessed January 22, 2026, [https://arxiv.org/html/2601.01844v1](https://arxiv.org/html/2601.01844v1)  
7. SpeechGraphs \- Ice-UFRN, accessed January 22, 2026, [https://neuro.ufrn.br/softwares/speechgraphs](https://neuro.ufrn.br/softwares/speechgraphs)  
8. accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC7987843/\#:\~:text=In%20this%20issue%20of%20Schizophrenia,also%20predict%20later%20psychosis%20onset](https://pmc.ncbi.nlm.nih.gov/articles/PMC7987843/#:~:text=In%20this%20issue%20of%20Schizophrenia,also%20predict%20later%20psychosis%20onset)  
9. Linguistic findings in persons with schizophrenia—a review of the ..., accessed January 22, 2026, [https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1287706/full](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1287706/full)  
10. Benzoate salt of 5-methoxy-n,n-dimethyltryptamine \- Google Patents, accessed January 22, 2026, [https://patents.google.com/patent/WO2023111544A2/en](https://patents.google.com/patent/WO2023111544A2/en)  
11. (PDF) Graph Analysis and Modularity of Brain Functional ..., accessed January 22, 2026, [https://www.researchgate.net/publication/317010352\_Graph\_Analysis\_and\_Modularity\_of\_Brain\_Functional\_Connectivity\_Networks\_Searching\_for\_the\_Optimal\_Threshold](https://www.researchgate.net/publication/317010352_Graph_Analysis_and_Modularity_of_Brain_Functional_Connectivity_Networks_Searching_for_the_Optimal_Threshold)  
12. Graph Theoretical Analysis of Semantic Fluency in Patients with ..., accessed January 22, 2026, [https://www.scienceopen.com/document\_file/c4944b7a-733d-4b6f-af8e-6037fe238863/PubMedCentral/c4944b7a-733d-4b6f-af8e-6037fe238863.pdf](https://www.scienceopen.com/document_file/c4944b7a-733d-4b6f-af8e-6037fe238863/PubMedCentral/c4944b7a-733d-4b6f-af8e-6037fe238863.pdf)  
13. Leveraging Medical Knowledge Graphs and Large Language ..., accessed January 22, 2026, [https://www.mdpi.com/1999-5903/16/8/260](https://www.mdpi.com/1999-5903/16/8/260)  
14. IoT-Based Preventive Mental Health Using Knowledge Graphs and ..., accessed January 22, 2026, [https://arxiv.org/html/2406.13791v1](https://arxiv.org/html/2406.13791v1)  
15. Knowledge and Ontology Enhanced Approach to Natural Language ..., accessed January 22, 2026, [https://scholarcommons.sc.edu/cgi/viewcontent.cgi?article=9230\&context=etd](https://scholarcommons.sc.edu/cgi/viewcontent.cgi?article=9230&context=etd)  
16. (PDF) Structural and Semantic Speech Graph Analysis of Dream ..., accessed January 22, 2026, [https://www.researchgate.net/publication/392527714\_Structural\_and\_Semantic\_Speech\_Graph\_Analysis\_of\_Dream\_Reports\_in\_Congenitally\_and\_Late\_Blind\_Individuals](https://www.researchgate.net/publication/392527714_Structural_and_Semantic_Speech_Graph_Analysis_of_Dream_Reports_in_Congenitally_and_Late_Blind_Individuals)  
17. SNOMED CT-powered Knowledge Graphs for Structured Clinical ..., accessed January 22, 2026, [https://www.researchgate.net/publication/396716032\_SNOMED\_CT-powered\_Knowledge\_Graphs\_for\_Structured\_Clinical\_Data\_and\_Diagnostic\_Reasoning](https://www.researchgate.net/publication/396716032_SNOMED_CT-powered_Knowledge_Graphs_for_Structured_Clinical_Data_and_Diagnostic_Reasoning)  
18. Derive insights from health data using knowledge graph technologies, accessed January 22, 2026, [https://knowlab.github.io/blog/2021/09/25/blog-kg-health-care/](https://knowlab.github.io/blog/2021/09/25/blog-kg-health-care/)  
19. Causal feature selection using a knowledge graph combining ..., accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC10355339/](https://pmc.ncbi.nlm.nih.gov/articles/PMC10355339/)  
20. Building High-quality Psychology Knowledge Graphs from Text ..., accessed January 22, 2026, [https://eudl.eu/pdf/10.4108/eai.29-3-2024.2347315](https://eudl.eu/pdf/10.4108/eai.29-3-2024.2347315)  
21. Constructing knowledge graphs and their biomedical applications, accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC7327409/](https://pmc.ncbi.nlm.nih.gov/articles/PMC7327409/)  
22. Depression Detection in Clinical Interviews with ... \- ACL Anthology, accessed January 22, 2026, [https://aclanthology.org/2024.naacl-long.452.pdf](https://aclanthology.org/2024.naacl-long.452.pdf)  
23. The promise of graph theory and network neuroscience \- PMC, accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC7987843/](https://pmc.ncbi.nlm.nih.gov/articles/PMC7987843/)  
24. Automated free speech analysis reveals distinct markers of ..., accessed January 22, 2026, [https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0304272](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0304272)  
25. speech discriminant analysis with fusion of emotions and features ..., accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC12060412/](https://pmc.ncbi.nlm.nih.gov/articles/PMC12060412/)  
26. Detecting depression, anxiety and stress in texts via emotional recall ..., accessed January 22, 2026, [https://arxiv.org/pdf/2110.13710](https://arxiv.org/pdf/2110.13710)  
27. DASentimental: Detecting Depression, Anxiety, and Stress in Texts ..., accessed January 22, 2026, [https://www.mdpi.com/2504-2289/5/4/77](https://www.mdpi.com/2504-2289/5/4/77)  
28. The Deterioration of Semantic Networks in Alzheimer's Disease \- NCBI, accessed January 22, 2026, [https://www.ncbi.nlm.nih.gov/books/NBK552151/](https://www.ncbi.nlm.nih.gov/books/NBK552151/)  
29. Functional connectivity of stimulus-evoked brain responses to ..., accessed January 22, 2026, [https://www.medrxiv.org/content/10.1101/2024.01.15.24301324v1.full-text](https://www.medrxiv.org/content/10.1101/2024.01.15.24301324v1.full-text)  
30. Analyzing lexical-semantic networks in Alzheimer's disease patients, accessed January 22, 2026, [https://www.cambridge.org/core/product/C010AB22A7AF88E4E04D7E5ED4A50545/core-reader](https://www.cambridge.org/core/product/C010AB22A7AF88E4E04D7E5ED4A50545/core-reader)  
31. Mitigating Hallucinations Using Ensemble of Knowledge Graph and ..., accessed January 22, 2026, [https://arxiv.org/html/2410.10853v1](https://arxiv.org/html/2410.10853v1)  
32. Unifying LLMs & Knowledge Graphs for GenAI: Use Cases & Best ..., accessed January 22, 2026, [https://neo4j.com/blog/genai/unifying-llm-knowledge-graph/](https://neo4j.com/blog/genai/unifying-llm-knowledge-graph/)  
33. Feeding Knowledge Graphs to LLMs for Graph Analysis \- Medium, accessed January 22, 2026, [https://medium.com/@tripoh/feeding-knowledge-graphs-to-llms-for-graph-analysis-9b25f3708617](https://medium.com/@tripoh/feeding-knowledge-graphs-to-llms-for-graph-analysis-9b25f3708617)  
34. A Systematic Review of Integrating Knowledge Graphs with Large ..., accessed January 22, 2026, [https://www.researchgate.net/publication/395198446\_A\_Systematic\_Review\_of\_Integrating\_Knowledge\_Graphs\_with\_Large\_Language\_Models\_Applications\_Models\_Evaluation\_Methods\_and\_Opportunities](https://www.researchgate.net/publication/395198446_A_Systematic_Review_of_Integrating_Knowledge_Graphs_with_Large_Language_Models_Applications_Models_Evaluation_Methods_and_Opportunities)  
35. The BSSO Foundry: A community of practice for ontologies in the ..., accessed January 22, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC11632217/](https://pmc.ncbi.nlm.nih.gov/articles/PMC11632217/)  
36. Interdisciplinary IoT and Emotion Knowledge Graph-Based ... \- MDPI, accessed January 22, 2026, [https://www.mdpi.com/2076-3417/12/19/9712](https://www.mdpi.com/2076-3417/12/19/9712)  
37. The mental functioning (MF) ontology: selected entities and relations., accessed January 22, 2026, [https://www.researchgate.net/figure/The-mental-functioning-MF-ontology-selected-entities-and-relations\_fig2\_328145335](https://www.researchgate.net/figure/The-mental-functioning-MF-ontology-selected-entities-and-relations_fig2_328145335)  
38. An ontological framework for organising and describing behaviours, accessed January 22, 2026, [https://pdfs.semanticscholar.org/b87b/aec5409568bf37f6b6293a11413239c58203.pdf](https://pdfs.semanticscholar.org/b87b/aec5409568bf37f6b6293a11413239c58203.pdf)  
39. Multimodal Data Fusion for Depression Detection Approach \- MDPI, accessed January 22, 2026, [https://www.mdpi.com/2079-3197/13/1/9](https://www.mdpi.com/2079-3197/13/1/9)  
40. Node-weighted Graph Convolutional Network for Depression ..., accessed January 22, 2026, [https://www.isca-archive.org/interspeech\_2023/burdisso23\_interspeech.pdf](https://www.isca-archive.org/interspeech_2023/burdisso23_interspeech.pdf)  
41. a knowledge graph of attention deficit hyperactivity disorder, accessed January 22, 2026, [https://d-nb.info/1322159335/34](https://d-nb.info/1322159335/34)  
42. ADHD-KG: a knowledge graph of attention deficit hyperactivity ..., accessed January 22, 2026, [https://pure.hud.ac.uk/en/publications/adhd-kg-a-knowledge-graph-of-attention-deficit-hyperactivity-diso](https://pure.hud.ac.uk/en/publications/adhd-kg-a-knowledge-graph-of-attention-deficit-hyperactivity-diso)  
43. Creating a Knowledge Graph From Video Transcripts With ChatGPT 4, accessed January 22, 2026, [https://neo4j.com/blog/developer/chatgpt-4-knowledge-graph-from-video-transcripts/](https://neo4j.com/blog/developer/chatgpt-4-knowledge-graph-from-video-transcripts/)  
44. Building Knowledge Graphs \- Neo4j, accessed January 22, 2026, [https://go.neo4j.com/rs/710-RRC-335/images/Building-Knowledge-Graphs-Practitioner's-Guide-OReilly-book.pdf](https://go.neo4j.com/rs/710-RRC-335/images/Building-Knowledge-Graphs-Practitioner's-Guide-OReilly-book.pdf)  
45. How to deal with privacy issues in knowledge graphs?, accessed January 22, 2026, [https://www.tencentcloud.com/techpedia/114644](https://www.tencentcloud.com/techpedia/114644)  
46. What are the challenges in maintaining a knowledge graph? \- Milvus, accessed January 22, 2026, [https://milvus.io/ai-quick-reference/what-are-the-challenges-in-maintaining-a-knowledge-graph](https://milvus.io/ai-quick-reference/what-are-the-challenges-in-maintaining-a-knowledge-graph)  
47. Knowledge Graphs: Opportunities and Challenges \- ResearchGate, accessed January 22, 2026, [https://www.researchgate.net/publication/369540824\_Knowledge\_Graphs\_Opportunities\_and\_Challenges](https://www.researchgate.net/publication/369540824_Knowledge_Graphs_Opportunities_and_Challenges)  
48. Knowledge Graphs: Opportunities and Challenges \- arXiv, accessed January 22, 2026, [https://arxiv.org/pdf/2303.13948](https://arxiv.org/pdf/2303.13948)

[image1]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGAAAAAYCAYAAAAF6fiUAAADEklEQVR4Xu2Yy8tNURjG35BLKMqAxEAoAykTl8g15JJioEwOhUSkyCVJJEmJEiURKRko/wB9kQEGBgaEEikGSsiAXN/nW3t11vdYl3PO3uem/auns/fzrrXXe/Zee+13b5GSkpLuZAkbHcoaNuphrGqX6oJqguPPdrbbwVbVfjY7lLWqy2ymuKb6o3qpWqGapDqveq+alcXaxTjVO/I+iMnJ6puYPF3uZjGr033DNYGJ5x4jppVZH/BItd7Zj4LOP1RDOaAcEBN/woEWgvEHs5mB2E82He6rlrLZAF/EjBUCsREeLwmSTzVEPNe6lgPMwO9sOtjZ52OY6i2bDRIbB/hyfK06y6bLJzEH7c8BIjZws8GdGVv7YycmdmfUA84PxnhM/iVn+5ezbcGSFMpNpooJvuGAh+BBWgDGHsKmQ+gCbBGzfBbBHjFjrCL/lbONB68PX2694IohOJwDHQRyC/6BDPswZn6zkYPPYsaYk2mDmLur4rQJgX5cHPQSmjmNclFMJeXTVdUVMaUZblu0RaWVYoGkc7wlps0Ux3uuGuXs58Weq+OqM6qebL8W0G4jmyB2AVarFqnmqearFkv6OdEMkHgoR4tdHjZl+xNV96rh3AwQc/wH5HNek2nfgnYn2AQI4Pb1sV11WKoXaZ+qX58WraEi//5RZqaYNrjLQKp9vaAAwDGXkd/jbJ9TjXb2XdD3FJvAntwYiL9gM8BR1ck6xA80H/bkxsDEQBs8EPH2zicqL18lnUMsjthONsFTMcFBHMjYISa+jgMtZKTE/5zFTiaU1bWCGVth00Nqoj4U85kkBPoGP+PYg/PyMt6JtRvkMJBNIvQ/Ytg+sWcbLhLacP0Ppkn1PSpGKi53pJrMx+z3SBa7aRu1EeSzm00CbY6xmeCgmFXAV6FMF/MCiFLWnhtX8FGG4vvTjayPD3y9TV6ATmevmHW4GSxXzWCzQJ6JWcq7HswilINFg/eFZtL1s9+CygafyYtkruoQmwVyW4qvyNoKStfNbOZgDBsFslB1nc3/gQobHco2NkpKSix/AYGG1+VrXKWbAAAAAElFTkSuQmCC>

[image2]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABAAAAAXCAYAAAAC9s/ZAAAAo0lEQVR4XmNgGAUgwAjEH4D4PxJ+i6ICAv4yIORBbAwwnwEi6YAmjgxA8jhBAgNEQTWaOAxsBGJjdEFkoMwAMWAbugQQcAHxM3RBbABkwEd0QSD4hS6AC8ACCRkkA3ENmhhOgM0AdD5egG7ANSAWReITBLcYIAYwA/FOINZBlSYM5jFADPAD4ntockSBBAZMb5AEFBkgmtPRJUgBp9EFRsFgBwCn7iceXggXuAAAAABJRU5ErkJggg==>

[image3]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA0AAAAXCAYAAADQpsWBAAAAxElEQVR4XmNgGP4gEoi3EIFRACsQiwPxfygWA2IeIOYGYlEgNgfiR3DVaACk4R+6ID5gwgDR1I8ugQ+A3AzSJIAkxgLE85D4GADmH2RwGYjl0cRQAEwTOsYJmBkgCu4DcRsQTwHiJ1AxnKCcAaLAA038LhJbGIkNBp8ZME0FxZ0XEv8nEhsMCLkfFMH7kAXYGCAaTiMLogGQPCj44WACVNAPWRAKAhggcnCnrQLiPwyQZIMezCAMEv8NxN+B2ACqZxSAAAC+hzh/O1JtGgAAAABJRU5ErkJggg==>

[image4]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFcAAAAYCAYAAACPxmHVAAACTUlEQVR4Xu2Xu0scURTGjy8wRCRGUBACYpVCIaJFCAg+K0VsYisWglgIdioIpo1JsEkVSIqAhaBNsEgR1Fox/0BgkUiIYFS0EBUf59u5lzlzVuex7hAW7g8+Zr7v3t29c+fMvbNEDofD4XA4HA5HgD5Whw6LmU+sUR0yjeJ8ilUjfJr80UFMvrJ6VFZOwXG/Z5UKnyoXrDLWDatb5LhAZMC2n/jNqfKdVavDCDLmiHE+Ejn8b3Pebvya35weS+RNHMCPdvpNWb8q/BbrVPi0uWZV6PAe7OQ1kjfuSr8p6yeFP2J9Ez415sxxgfwqBXhs4FtE9pz1UXiARy4OqJh8hDG8oWhmzREFIK/jhfElIhtnvRb+ITSwrnSowQD2hcedloME86w64d+xFoUPYzBPYQzYD+KC/ivCr5pMsqH8NmtIZRYU1H28ZY1R7vfngA7Dwv81mUTfITy2SdfFJOBmV+kwhCfkjVkWAPyh8DYL85KXOlB0Ufjn6THldoDXOzY2GTBBXrsVHrNC85n1TIcR9NPd14F9xfKUNWPOlyl4HXdV6SsdKCInF6DDtDmvN15+KCPOAaoElZsW/3QQA7tP2GrrNH7PdiDvzUiCpeenyiQFmdw28id012S/RKYf/w8Uf71NygDlvqvGBUubHfO6yXCj4C/JfzOy7FBwvW1inQmdKw9JYk1uUrD+6gkvRqImpiCVmxT7hSOBtPiw1/ElkPr8l8n9wdpkNeuGIgN/PvAqVq0bDGGTiyUCbyIHrGNWb7DZEUWrDhwOhyNPbgEano8ix/0HHQAAAABJRU5ErkJggg==>

[image5]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABcAAAAYCAYAAAARfGZ1AAABA0lEQVR4XmNgGAUDDeYB8Scg/o+EPwJxH7IiJJAMxF8ZIOp2oMnhBDCD8YGzQBwPZTMzIPSww1VgAYwMEEUgzbgAExD/BmI5JDFuBoi+X0hiGCCbAaLIC10CCXgwYPcdNjEU8JKBgAIomAvEimhiBA0nqAAH4GKA6HuMLoEMQApOoAsSAb4xEHAUofB2QheAgnwGiD5QqsEJXjPgtx2U5tGBMRD/QxfEBvCFdw0QO6KJiQDxdzQxrGEOywgX0SWAQJYB01KQ+vdoYiCArg4M+hkgEoFo4jOg4hfQxGG+RMcoQbSYAZKr/kIl0BX+YYB4XQamAQii0dQh451I6kbBKBgMAAACxlJmlq8sSwAAAABJRU5ErkJggg==>

[image6]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABcAAAAYCAYAAAARfGZ1AAABHElEQVR4Xu2TrW5CQRCFT4trSCox4KuoRENQOFKHbSoaNK7hEUDUoDAYHgDFE2BIqOEVCEG1aQrhr8wwu2HuQBdcEfdLTnLnnJl79252gZj/pk36Iv0qfZIauknxRFpA+nqk22h8Gv/iEF3Ss6rHkJk75R1xA2ka2sBgF/Do6onyjqhCmko2MKxIW1XncMGipji/JafoQ+ZSNtDY372EV8hMxQYWbhpYMwCfJD4p36QHk0U4t98FayiKkNmaDTwzhLeEz3yI4JaGwjdS3j3fQ/peDvEeP8/HOULCBR82IDKIfvTd1T/KY/5cXBMSlI3fcv5IeUnnafi2slfXZoe0JG0gl8J/ncX1mjQnpf2AIwvp4cvEOT/zgYiJuTZ2Fw5Qp+ACIvMAAAAASUVORK5CYII=>

[image7]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA8AAAAXCAYAAADUUxW8AAAA30lEQVR4Xu2SPQ4BQRzF/z4ajYuQaJxA5SQaQuUGOoV7aBQSjdBLJLiAkgYh4iNCeLMzs2aeJdHvL/klO+/t7MxkViSmBudwAWcw79cBUziCAy4sT+OVC5CFJ7jmwnKEd9EfSFGn2HNgKcAmLImePPbrAJVH0pP3anb7zIQDi/tyx4zrTlaBZWfswefh1VfOs0cC9injyVHHCGjAYkSmJrTN+OZ0HjsODHb1HGxRF/JtS0PR3RJmqAtIi/7tokjK59lD1L1u5Mf9gTO8cNiFB7gVfU0Pvw5Rf16Vw5g/eAFYLTaYStM1ZQAAAABJRU5ErkJggg==>

[image8]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACsAAAAWCAYAAABZuWWzAAAA2ElEQVR4XmNgGAWjYBSMglFABPiJLkAuYAbiSiDOR5egIogEYl10QVJBOxD/grK5oez/CGmqgt/oAqSAaAaIwziQxM5CxWgBNID4JLogsQDkqOdYxL6giWEDykBsQgYOZ4DEHsjhRIMQBojD0tHEQWKg9EsImAOxHxk4ngFihz0DCWAHA2Z0y0HFWNHEqQV4gPgGuiAxYAoDpmOXIIktRZagEviHLkAsAOV8ZMe6QfkwMXSPUAocgdgCXZAU4MyAcGA2VAzkexBfCKaISuAvusAoGAWjYBAAAHzHLzPKoXMjAAAAAElFTkSuQmCC>

[image9]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACsAAAAWCAYAAABZuWWzAAAA70lEQVR4Xu2WoQoCQRRFnxYNYhTEJGq0mU1m/QOjySqYBJNWv0DQH7D5BTZ/QpOYBJOI6HvMLox3t+xzwghz4IY5sztceMyyRIFAgjonj9I3Tpx3lALsecmWTNm/QIo+UPqKlJ2jdMgBhZYGmbJFzoyz5uS+nvidGmeMUsOGTNkbmQvWjtauC79QaJBizxS3A/crMrkryqxIsUWKu4CzqXA6inTJnN0jBVUyL5csJ+MXt7Ic0uT0FRmQOXtICkaU/L5OItcC74I7iizEY7GR9RmcC5xdsJglrF1R5kxRapAfGCko2cOeK44oAoGAR3wAcmUz8rI9vCgAAAAASUVORK5CYII=>

[image10]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAF8AAAAWCAYAAACmG0BRAAAC80lEQVR4Xu2YyeuNURjHH7OQhWHjL1AyFJmyQEIWInulJAuhyFhKiYWNRFaSjWkhJRaUMmZIUbb8NkoyDxkynu99znGf9/s757w33d997697P/Wt93yfe4Z73jM894p06dKluQxjow9YxUYX5SUbTea00zw2+zNXnP40qDLesOF55fRL0u1cl2I/L4rhGstExxpjrdN7qdd/VgzX+CbFPrYXw9WSmhgwQdKxwDrJr8rNTjdE29lJscBPNgxl/QM7uTH2OK1hs2oGiQ74MQcMqS8UKIuHXZGanMlOB9n07HJ6xGaEj06bRNs/TDHwmo12YKvogJeTj9UaiE2Y5T4bRKj/xD9PMjFwxmk0eQF8fjabxFTR7wFSLzjmVc4H6T0wnLGrTXmWeWaOOY1n0zDA6aJ/Hina16d6uAb3b8nFAudFdzC4KlpnYT1c4x6V24KwUuY4LXDa5suNUvbZjU7TTfm3aB28lMAP82zBIihrH9jPDPRle4fgTlpiym1BOO97nPY7HXF67r1GGON0nE2Cs6Clou2H3TBRtO8Ye6WxsSDbsXwRrRd+e8QyqMpByoVBYkIsT83zWCmuUssdSccCsckLuw2cFT2OYpyUeH2LPe+th3oPfLmsDQsu/xkNapSv81/g7OWBDRHd7oHv5pnhugyOgEtsOo6K1kWOnmvjhOTj4ILUz3tLeMFYHLcolmOxaPLRiHJ3XSl2BcZA49fY9MwVTe1ybJF0phL6zr3cHZIfH0jFd4vG8KOLL9/KGSrFrRkD8cFset6yEQG5d4oe0fZxrqdYKenJDXxlw1C2uCrjkOjAOL8HK6R8VSJFzbFItI0RHPDgskZ8OAeI3OQ9lN4XuuWu5Ou3nHOiaVhI+VjwkfphRU3zdRikbvPZNHx2eie6O/B8oBj+B2JlYEw2VQUbRHcVJh79pFJV7O5TbPZ38IJaxWWn22x2MmV/JzSbtjo6qgR/gI1js4/ZJ/p7oOOpahXedJrCZqcxk40Wsp6N/sRf6QzOrl010sEAAAAASUVORK5CYII=>

[image11]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA8AAAAXCAYAAADUUxW8AAAAlklEQVR4XmNgGNbAHYivoQsSC/5DMclgKQOZmpmA+BMDmZrfADELAxmadYF4FZT9h4FEzciKQSFNtOZmIPZB4m9ggGgWQRLDCX6g8bsZIJod0cQxADbnOTNAxFvRJZDBMiA2RRcEAikGiObN6BIwIAfEv9EFkQBI8xN0wQAg/smAiMt9qNJg/neoHAifAWJjFBWjYLADACCOJ7pducxLAAAAAElFTkSuQmCC>

[image12]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAD4AAAAYCAYAAACiNE5vAAABg0lEQVR4Xu2XPS8EURSGXx8RJQmNX6ChUWg0EolGL34ApVpPRSEaFSFEo0GlUxO96CQkNCQiiAThPc6d7N0TI3MnEzM7M0/yZGfeO2f3nszdO7tATU2NxyS9sGEV+HK2Ij1IOfc9tF7j/fQajXkHz72dPiFlcUFINfd72omUxQUheO5DdN8dfyCwuEAEN+5fLDt6UHGBCGp8kU5554fQ4j4vy4ppuhvjDt2mW3STbtC1n6rkBDX+Zs5XoMXjJhfG6JENyQKds2EOJG78ErqT+75Ci+e96yJG6IANySzttmEOJGpcGji1IRmGFstSy5oJuhzgkpYlJlHjcRd0QcfOTS6PO9nxfQbpAXSlFIE/G5cleQdd0r8hm5oUv3vZqnu1byr7gWDzvIhtfJ0+0gdo48/Nw/hEY1zuotzhUTfW68YtbYj5sH9E5nxLb5xyLFkmnNEZG0I3wWMblonorp40pbo6olVRSuTRd2VD5L/Mc6EDFWtcNg75qfsC/fNfKUr9vS4F3yLddDyzuqe+AAAAAElFTkSuQmCC>

[image13]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAkAAAAYCAYAAAAoG9cuAAAAg0lEQVR4XmNgGDqADYjvowuig5VA/B9dkPqAGYgXAXEAugQMSAPxIygb5J52JDk4QHYoiH0ViQ8HqkhskKI4JD4GcGYgwvtHGIhQBFIA8wBOAFIUjy6IDNwYiLDqJAMORX+A2AfKBilYgJBCAJCEARA/BOLnaHJwEAnEC4FYHF1igAAAaJQam83eM3EAAAAASUVORK5CYII=>

[image14]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAcAAAAXCAYAAADHhFVIAAAAaElEQVR4XmNgGHigAMT30QVh4C0Q/0cXpAx0AnECuiAI/IDSIPsckSVmAjETlA2SdEWSY6iF0v0MeFwKkihEFwSBPAaELmEgNkGSA0u8g7IfI0uAwDMgPsQAsT8TTQ4MAoBYDF1w6AAA4oAS3/pLqloAAAAASUVORK5CYII=>

[image15]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABMAAAAXCAYAAADpwXTaAAAAVUlEQVR4XmNgGAWjgKpgL7oAJeAfugAlwAaIy9AFKQHngNgcXRAETMjEt4B4HwMa8CMTX4NiFgYKwUQg9kYXJAcoAnEnuiC54BO6ACXgMLrAKBhuAACnlhESw2iRqwAAAABJRU5ErkJggg==>

[image16]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA8AAAAZCAYAAADuWXTMAAAA9ElEQVR4Xu2QsQ4BQRCGRzRItCqdRqWh0EqUdCoP4DVQ8AYSlegVHoBEp6Cio9GLCImECjuZWcbcZW0r8SWT3fv+uZ27Bfgj6Zt6mDryejNV/OgIoQLU3FA+x76p/IshUENcecsYKA9QBQrqOhCUgXq6OkAZeqoCe1ZSzFjidBdpoL61lL5TO0B9LSsiLHxePgP1ZaxIsbha4SAwJMpiKWUIWaC+gQ5Q3rVUBKZa7L8gMd5PTPXYTUUeCoYjU3vhTqY2QIfjxTo5AB2yAPoN3NdEnhD7r2xNlcQzfoE3O6DpF17zn7GbNrxvea4yLwqmklr+ME9Ap0Q/l+OxzAAAAABJRU5ErkJggg==>

[image17]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA4AAAAYCAYAAADKx8xXAAAAmElEQVR4XmNgGDlgMxD/JwHDAYgThiwAFUNRBAQayGJCDBAbkQETA0TBBTRxEHgEY2wFYkYkCRAoYIBo9EcTZwPiPhgnH0kCBt4zYDoTBASAWBxdEBlg8x9BwMwA0XQGXYIQKGeAaPRGlyAEPjOQ4UwQIMt/oOAmy3+zGSAaE9DEsYIgIP7GAIm7t1AM8ucvBjKcPAoGBAAAiastbKanIo0AAAAASUVORK5CYII=>

[image18]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAIQAAAAWCAYAAAAB6jTvAAACK0lEQVR4Xu2Yv0tVYRjHv4VJRpCDk44i2FAUCDapISKEBE7hIEF/gFvi0BbSkC0NOejqYDQ06uyiREMg4aCzS4r9Es2snm/POd7j07l5zvU9eDk+H/ii9/t97z2Pr+957/MewHEcx3GCMij6aE3n/PI7Uj2yKfqBSo1fRVvRz9ibOBrtnJo51PeCIG3Q+h7bQPgAzYZt4OTnougL6n9BvITWx3ot96DZkg2c/HwSNaDYBTEpumzNnByien3voVmf8U/LvjXKzg3R6+j3n6g+4SF4Y42csLZtawp3oNmqDQIwAp2jc0NyAfCEUeSCYGN4wZoZuQat7ZmoXdQhui3aiPz+ytDgHFijrDwVDSVev4VObkvCCw23/Vp4Aa2NR2P+86kB0Uzk91SGBqdTtGLNMrJnXj+HTu5d46fRJOqqUbzGI+Tjf/3DPDS7ZYMUuLvYerLoAfTYy8VRStagJ4ukdqETO5YYV41m0f0axWs8QT74ns/WjIg/c9EGKXTj33qy6CH0Gr0oIa2iZWsKN6F/9KwNAsLGNW8f0QKta9wGEWyKmY/aIBBXoTdQaam29TZCs3c2CMS66JI1MzANrSvtvfFx+ZcNAlLkZ58pfA7ATp9fDWnEd2JRXfWCNTLCmtIWMfsQ+js2CAj7KR5rS8cr6MTx+T8XxLfj8d+mLc7ZT3Br5/dtKKZEV6x5At+hdfAOjRdFvBtw0fK5xvWj0cVQ66nIcRzHcRzHccrNH4NYjqb415oXAAAAAElFTkSuQmCC>

[image19]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAIQAAAAWCAYAAAAB6jTvAAAA+klEQVR4Xu3ZPw4BURAG8IlCpdbrxRkoqJXuoqF1AA0h/hxEHIKIO0hUIgjzMvs2m8nuvhXNZny/5GtmRjUb+zxEAAAAAL+bcK6cd5Qb56Jqx3ga/oZffpo7ZffAKLfwvS5GaiT9kaqDUQOShXd0IyHvGwSMOVB42Xgg/kiRZReZASPcone6mNAjmQn92mhxNhlZc1acJWfBmXNm8jEoE39+aKt60plkpq4bYM+Jwq8C13/pItgUOhv4A2dFN1I0SC66vgmUjFt21v3DmKTf1A2waUiy8K6q90murh+qDkZNSc4E/nXh8iS5onb/ZWw51XgaAAAAAAAgzwdsGki1pOhCFAAAAABJRU5ErkJggg==>

[image20]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFAAAAAaCAYAAAAg0tunAAAA5UlEQVR4Xu3WPwtBURjH8YeUKEoki7wHgwx2pbwBs7J6HRaLjQglZTF6DcpiM1pNvAB/frd76p57XPdkdP0+9S3ncSzP4F4RIiIiIiJXFjVRy4gsKugZUs+7SqaMuEvqa7MLemhnm+WHFmiOZmiKJmisfhMZzvK2xqyr5mTh/L8FLWotwXMy7CR4Uc7sag5DDL4sMlbyvsCCmjlPZLLIi3+BcXXuaDOyaIj3unJCOf/XRERERPSHkqionVPaZ93IHGhKKGEOo26IzqiNyuiG9iitX1LqKGYO4Yg2qIpq6IDuvhs/7gXq+zS+Mp2R7QAAAABJRU5ErkJggg==>
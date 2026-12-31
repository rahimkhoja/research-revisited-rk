# Document parsing and figure reading — benchmark evidence

Status: research note, Dec 31 2026. Corrects a recommendation in `DESIGN_HISTORY.md` §4.

Context: the corpus audit (`research/CORPUS_AUDIT_1950_1980.md`) shows ~19,500 documents
over 100 pages (19.03% at 101–500, 1.20% over 500), p90 = 174, p95 = 261, max = 3,580.
Retrieval is therefore not optional for roughly a fifth of the corpus, even though the
median document (35 pages) fits in context comfortably.

---

## 1. The correction: Docling is not an equal alternative to PP-StructureV3

`DESIGN_HISTORY.md` §4 recommends page/cell/figure geometry "via **Docling** or
**PaddleOCR PP-StructureV3**", presenting them as interchangeable. On OmniDocBench they
are not close. Overall edit distance, lower is better:

| Pipeline | OmniDocBench Overall Edit ↓ |
|---|---:|
| MinerU | 0.133 |
| PP-StructureV3 | 0.145 |
| **Docling 2.14.0** | **0.589** |

That is roughly a 4× worse edit distance for Docling. On the newer scale PP-StructureV3
scores 86.73 overall (text edit 0.073, formula 85.79, table TEDS 81.68, TEDS-S 89.48).
English-only figures for PP-StructureV3: overall edit 0.145, text edit 0.058, formula
CDM 81.8, table TEDS 77.2.

**Action: drop Docling from the recommendation.** If the geometry track matters — and it
does, because it is what makes a numeric citation checkable — use PP-StructureV3 or
MinerU. Docling's convenience is not worth that accuracy gap on typewriter-era scans.

### PP-StructureV3 has a component we specifically need

It ships specialized models per element type: **PP-TableMagic** (tables),
**PP-FormulaNet_plus** (formulas), **PP-Chart2Table** (charts), and PP-OCRv4_seal
(stamps), and reaches state-of-the-art on OmniDocBench for English and Chinese.

`PP-Chart2Table` is directly the plot-digitization problem from `DESIGN_HISTORY.md` §4 —
converting a chart into a structured table rather than having a general VLM describe it in
prose. That is a better-shaped tool for reading values off vintage curves than
DePlot-then-WebPlotDigitizer alone, and worth evaluating against them in the gold set.
The seal/stamp model is also incidentally useful: it may help the `p=1`
classification-marking parse in `MASTER_PLAN.md` §4.1.

### The field has moved since the note was written

OmniDocBench is now at v1.6 (1,651 pages, including a 296-page **hard subset**, with
multigranularity adaptive matching to reduce fixed-granularity matching bias).
MinerU2.5 and MinerU2.5-Pro, PaddleOCR-VL-1.8, Dolphin-v2 and Infinity-Parser2 have all
appeared. Any parser decision taken from a note older than a few months should be
re-benchmarked before it is built on. The gold-set plan in `DESIGN_HISTORY.md` §4 is the
right response to this churn and should be built early.

---

## 2. Where RAGFlow is genuinely stronger than previously credited

The earlier assessment in this repo and in conversation undersold RAGFlow's figure
handling. Correcting that:

- Since **0.19.0** RAGFlow supports a configurable `image2text` multimodal model. Once one
  is configured it appears as a PDF parser option alongside `deepdoc` and `naive`, and is
  used to pull data out of charts — explicitly framed by RAGFlow as fixing a known RAG
  pain point, that chart data is important but hard to extract and retrieve.
- Its extraction prompt is appropriately conservative: apply Markdown structure strictly
  from the image layout, and **do not create a table unless an actual table exists in the
  image**. That is the right instinct for a project that must not invent structure.
- Embedded images (diagrams, charts, photographs) are extracted and indexed separately and
  are retrievable by query; tables are emitted **with cropped images**, and for complex
  layouts keeping the image retains more context than converting to text.
- Multimodal embeddings can be configured for image-heavy knowledge bases.

That last set matters for a corpus where the top file by size is 1,794 MiB across only
202 pages — i.e. image-heavy scans where text conversion loses the most.

### What is still unverified

**I could not find DeepDoc evaluated on OmniDocBench, olmOCR-Bench or any comparable
public leaderboard.** PP-StructureV3 and MinerU have published numbers; DeepDoc does not
appear in the tables surveyed here. So "RAGFlow's document processing is better" is
plausible on features but **unevidenced on accuracy**, while PP-StructureV3's standing is
measured. This is the same gap `DESIGN_HISTORY.md` §4 already flagged ("no peer-reviewed
accuracy benchmark on historical scans") and it has not closed.

The chunk-level vs. cell-level citation limitation also still stands, and is unaffected by
the image2text improvements: better figure *reading* does not give you cell-level
*provenance*.

---

## 3. VLM figure reading: works, and hallucinates

Both are true and the project needs to hold both.

**Evidence it works:** NVIDIA's RAG blueprint reports that on a chart-reading question,
the system answered 38% (accuracy 0.0) before enabling VLM inference and 64% (accuracy 1.0)
after — a precise reading of a charted percentage that text-only retrieval got wrong.

**Evidence it fails in exactly our failure mode:** work on flowchart QA finds that
summarizing a diagram as text via VLMs is "prone to hallucinations, difficult to quantify
accuracy, and potentially may lose out on various conditions", with published examples of
GPT-4-Vision descriptions containing incorrect content.

For this project the consequence is specific: **a VLM-read value from a figure is a
hypothesis, not evidence.** It may enter `evidence/inputs.json` only with its page, bbox
and crop, and must clear the same two-track numeric gate as any other extracted number —
verbatim check where a printed value exists, dual-engine agreement, physics sanity. A
digitized curve point that only one engine produced and that no printed number
corroborates is `method-limited` at best, never a baseline target.

---

## 4. Recommended split

Separating the two jobs that have been conflated:

| Job | Tool | Why |
|---|---|---|
| Page/table/figure geometry + formulas | **PP-StructureV3** or MinerU2.5 | Benchmarked SOTA; Docling is 4× worse |
| Chart → structured values | **PP-Chart2Table**, benchmarked against DePlot + WebPlotDigitizer on the gold set | Purpose-built; prose VLM description is the weaker form |
| Retrieval over the ~19,500 long documents | RAGFlow, or any retriever | The real need the audit establishes |
| Text / LaTeX authority | **GLM-OCR markdown, unchanged** | Already validated on this corpus: 93,010 anchored files match physical page counts 100.00% |

RAGFlow's role is therefore **finder, not authority** — which is where the earlier
assessment landed, but now for a better-evidenced reason, and with its figure handling
credited properly.

One structural caveat before building any of this: the longest documents are mostly
`SPECIAL_PUBLICATION`, `CONFERENCE_PAPER` and `OTHER`. A 3,460-page special publication is
likely many separate papers bound together, not one argument. For those, an intake-time
**document splitter** is cheaper and more useful than retrieval across the whole volume.
Check the top 20 by page count for this before sizing a retrieval stack.

---

## Sources

- OmniDocBench: https://github.com/opendatalab/OmniDocBench (CVPR 2025)
- Pipeline comparison incl. Docling 2.14.0: https://github.com/dantetemplar/pdf-extraction-agenda
- PP-StructureV3 component models and OmniDocBench standing: same, and Dolphin-v2 (arXiv:2602.05384) Table 4
- OmniDocBench v1.6 protocol and hard subset: PaddleOCR-VL-1.8 (arXiv:2612.04209) §4.2.1
- MinerU2.5 (arXiv:2509.22186), MinerU2.5-Pro (arXiv:2604.04771)
- RAGFlow 0.19.0 image2text: https://www.53ai.com/news/MultimodalLargeModel/2025060550937.html
- RAGFlow image/table handling: https://zilliz.com/ai-faq/can-ragflow-handle-images-and-tables-in-documents
- VLM chart-reading gain: https://docs.nvidia.com/rag/2.3.0/vlm.html
- VLM diagram hallucination: arXiv:2507.22938

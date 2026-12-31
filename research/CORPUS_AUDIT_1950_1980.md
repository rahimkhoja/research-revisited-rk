# NTRS Corpus Real-File Audit (1950–1980)

*Generated 2026-12-31 by opening every real PDF on disk with PyMuPDF (`pymupdf 1.27.2`, excluding `*.chunks/` slices) and reading every real OCR Markdown file on disk across `1950–1980`, plus cross-checking `manifest.jsonl`. Runtime: 439.61 s (16 CPU workers).*

---

## 1. Executive Summary (PDF Page-Count Audit)

| Metric | Verified Real-File Value |
|---|---|
| **Total PDF files on disk (1950–1980)** | **96,277** *(all 96,277 readable; `0` corrupt on disk; `0` duplicate IDs; `44` additional `pdf_corrupt` manifest rows have no PDF on disk → `96,321` total manifest rows)* |
| **Total PDF pages** | **6,870,260** |
| **Total PDF size** | **774.47 GiB** (`831,577,598,607` bytes) |
| **Minimum** | **1** page |
| **Median (p50)** | **35** pages |
| **Average (mean)** | **71.36** pages |
| **Longest (max)** | **3,580** pages (`1963/orig/OTHER/NTRS-19630012050.pdf`, `648.30 MiB`) |
| **Percentiles** | p10 = `5`, p25 = `16`, p50 = `35`, p75 = `82`, p90 = `174`, p95 = `261`, p99 = `534.24` |
| **Manifest cross-check** | **96,277 / 96,277 (100.00%) exact match** — `0` missing files, `0` unlisted files, `0` page-count mismatches vs. `manifest.jsonl` |

### Page-Count Distribution Buckets

Because "between 50 and 100" and "between 100 and 500" share boundary points (`50`, `100`, `500`), both clean disjoint conventions and exact boundary counts are reported below:

| Bucket (Disjoint: `<50`, `50–100`, `101–500`, `>500`) | Files | Share |
|---|---:|---:|
| **Under 50 pages (`1–49`)** | **59,109** | 61.39% |
| **50 to 100 pages (`50–100` inclusive)** | **17,685** | 18.37% |
| **101 to 500 pages (`101–500` inclusive)** | **18,324** | 19.03% |
| **Over 500 pages (`501+`)** | **1,159** | 1.20% |
| **Total** | **96,277** | **100.00%** |

*Alternative half-open boundaries (`[1, 50)`, `[50, 100)`, `[100, 500]`, `>500`):* `<50` = **59,109**, `50–99` = **17,454**, `100–500` = **18,555** (`100–499` = `18,549`), `>500` = **1,159**.
*Exact boundary counts:* `pages == 0`: **0** · `pages == 50`: **658** · `pages == 100`: **231** · `pages == 500`: **6**.

---

## 2. Ten Biggest PDFs

### Top 10 Biggest by Page Count

| Rank | File (`doc_id`) | Relative Path | Year | Category | Pages | Size (MiB) |
|---:|---|---|---:|---|---:|---:|
| 1 | `NTRS-19630012050.pdf` | `1963/orig/OTHER/NTRS-19630012050.pdf` | 1963 | `OTHER` | **3,580** | 648.30 |
| 2 | `NTRS-19750025186.pdf` | `1975/orig/SPECIAL_PUBLICATION/NTRS-19750025186.pdf` | 1975 | `SPECIAL_PUBLICATION` | **3,460** | 275.34 |
| 3 | `NTRS-19780017105.pdf` | `1978/orig/OTHER/NTRS-19780017105.pdf` | 1978 | `OTHER` | **2,483** | 38.61 |
| 4 | `NTRS-19730019475.pdf` | `1973/orig/CONFERENCE_PAPER/NTRS-19730019475.pdf` | 1973 | `CONFERENCE_PAPER` | **1,774** | 744.32 |
| 5 | `NTRS-19660022716.pdf` | `1963/orig/TECHNICAL_MEMORANDUM/NTRS-19660022716.pdf` | 1963 | `TECHNICAL_MEMORANDUM` | **1,663** | 131.58 |
| 6 | `NTRS-19780021563.pdf` | `1976/orig/SPECIAL_PUBLICATION/NTRS-19780021563.pdf` | 1976 | `SPECIAL_PUBLICATION` | **1,540** | 38.19 |
| 7 | `NTRS-19760004519.pdf` | `1975/orig/OTHER/NTRS-19760004519.pdf` | 1975 | `OTHER` | **1,494** | 82.01 |
| 8 | `NTRS-20150021827.pdf` | `1951/orig/OTHER/NTRS-20150021827.pdf` | 1951 | `OTHER` | **1,487** | 643.43 |
| 9 | `NTRS-20050019296.pdf` | `1959/orig/CONTRACTOR_OR_GRANTEE_REPORT/NTRS-20050019296.pdf` | 1959 | `CONTRACTOR_OR_GRANTEE_REPORT` | **1,470** | 294.50 |
| 10 | `NTRS-19770020529.pdf` | `1977/orig/TECHNICAL_MEMORANDUM/NTRS-19770020529.pdf` | 1977 | `TECHNICAL_MEMORANDUM` | **1,425** | 77.95 |

*(Next five by page count: #11 `NTRS-20050019295.pdf` 1,419 pp; #12 `NTRS-19720012248.pdf` 1,410 pp; #13 `NTRS-19720022271.pdf` 1,382 pp; #14 `NTRS-19660028656.pdf` 1,353 pp; #15 `NTRS-19720014236.pdf` 1,321 pp.)*

### Top 10 Biggest by File Size (MiB)

| Rank | File (`doc_id`) | Year | Category | Size (MiB) | Pages |
|---:|---|---:|---|---:|---:|
| 1 | `NTRS-19740073428.pdf` | 1967 | `TECHNICAL_MEMORANDUM` | **1,794.07** | 202 |
| 2 | `NTRS-19780014410.pdf` | 1977 | `OTHER` | **1,016.56** | 921 |
| 3 | `NTRS-19740022592.pdf` | 1974 | `CONFERENCE_PROCEEDINGS` | **1,005.85** | 1,008 |
| 4 | `NTRS-19780006521.pdf` | 1977 | `CONFERENCE_PROCEEDINGS` | **978.15** | 827 |
| 5 | `NTRS-19750022163.pdf` | 1975 | `CONTRACTOR_REPORT` | **876.05** | 416 |
| 6 | `NTRS-19790075279.pdf` | 1973 | `TECHNICAL_MEMORANDUM` | **860.10** | 405 |
| 7 | `NTRS-19760026194.pdf` | 1976 | `CONTRACTOR_REPORT` | **830.58** | 447 |
| 8 | `NTRS-19710029218.pdf` | 1971 | `CONTRACTOR_REPORT` | **830.41** | 371 |
| 9 | `NTRS-19730024039.pdf` | 1971 | `CONTRACTOR_REPORT` | **824.51** | 649 |
| 10 | `NTRS-19760010413.pdf` | 1975 | `CONFERENCE_PROCEEDINGS` | **802.97** | 892 |

---

## 3. OCR Markdown Real-File Audit

| Metric | Verified Real-File Value |
|---|---|
| **Total OCR `.md` files on disk** | **96,235** / 96,277 valid PDFs (**99.96%** coverage) |
| **Valid PDFs missing OCR `.md`** | **42** *(34 in 1954–1960; 8 in 1970–1978)* |
| **Total OCR Markdown size** | **8.922 GiB** (`9,580,254,877` bytes; `9,557,661,983` chars) |
| **Empty (`0`-byte) `.md` files** | **0** |
| **Legacy nested `<doc_id>/<doc_id>.md` files** | **0** |
| **Doc-level `<!-- ocr_failed: ... -->` files** | **0** |
| **Chunked PDFs (`*.chunks/` dirs on disk)** | **19,210** |
| **Anchored `ocr_vllm.py` files (`<!-- p=N -->`)** | **93,010** — **100.00% (`93,010 / 93,010`) match PDF physical page count exactly** (`0` fewer, `0` more, `0` duplicate markers) |
| **Unanchored legacy `ocr_run.py` files (`0` page markers)** | **3,225** *(1950: 748, 1951: 895, 1952: 889, 1953: 688, 1970: 5; `0` in all other years)* |
| **Total `<!-- p=N -->` OK page markers** | **6,732,154** |
| **Total `<!-- p=N OCR failed -->` placeholders** | **287** pages across **13** files *(1965: 4/80 pp; 1966: 1/31 pp; 1968: 2/18 pp; 1969: 6/158 pp)* |

### Top 10 Biggest OCR Markdown Files (by Size)

| Rank | `doc_id` | Year | Category | MD Size (MiB) | Chars | PDF Pages | `p_ok` | `p_fail` |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| 1 | `NTRS-19680026167` | 1968 | `TECHNICAL_MEMORANDUM` | 13.49 | 13,750,505 | 1,149 | 1,149 | 0 |
| 2 | `NTRS-19660017606` | 1966 | `CONTRACTOR_REPORT` | 10.78 | 11,113,687 | 769 | 769 | 0 |
| 3 | `NTRS-19660017609` | 1966 | `CONTRACTOR_REPORT` | 9.53 | 9,791,554 | 680 | 680 | 0 |
| 4 | `NTRS-19630012050` | 1963 | `OTHER` | 9.36 | 9,791,175 | 3,580 | 3,580 | 0 |
| 5 | `NTRS-19660017608` | 1966 | `CONTRACTOR_REPORT` | 9.24 | 9,480,855 | 650 | 650 | 0 |
| 6 | `NTRS-19660017607` | 1966 | `CONTRACTOR_REPORT` | 7.94 | 8,133,589 | 561 | 561 | 0 |
| 7 | `NTRS-19640000190` | 1963 | `CONTRACTOR_REPORT` | 6.76 | 7,086,708 | 792 | 792 | 0 |
| 8 | `NTRS-19640000191` | 1963 | `CONTRACTOR_REPORT` | 6.63 | 6,955,076 | 792 | 792 | 0 |
| 9 | `NTRS-19640004263` | 1963 | `SPECIAL_PUBLICATION` | 6.48 | 6,705,003 | 530 | 530 | 0 |
| 10 | `NTRS-20090021916` | 1963 | `SPECIAL_PUBLICATION` | 6.39 | 6,599,204 | 531 | 531 | 0 |

---

## 4. Breakdown by Category

| Category | PDFs | Total Pages | Median | Mean | Max | `<50` | `50–100` | `101–500` | `>500` | PDF GiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `CONTRACTOR_REPORT` | 44,521 | 4,486,687 | 62 | 100.78 | 1,410 | 18,831 | 10,920 | 14,026 | 744 | 440.25 |
| `OTHER` | 26,483 | 841,189 | 22 | 31.76 | 3,580 | 21,761 | 3,567 | 1,103 | 52 | 135.73 |
| `TECHNICAL_MEMORANDUM` | 12,262 | 771,081 | 33 | 62.88 | 1,663 | 8,361 | 2,173 | 1,608 | 120 | 98.05 |
| `CONFERENCE_PAPER` | 7,784 | 146,899 | 14 | 18.87 | 1,774 | 7,547 | 176 | 56 | 5 | 21.35 |
| `PREPRINT` | 1,323 | 50,559 | 29 | 38.22 | 485 | 1,077 | 186 | 60 | 0 | 4.63 |
| `SPECIAL_PUBLICATION` | 1,100 | 227,084 | 130 | 206.44 | 3,460 | 191 | 225 | 573 | 111 | 35.06 |
| `TECHNICAL_PUBLICATION` | 746 | 43,493 | 42 | 58.30 | 658 | 439 | 223 | 83 | 1 | 2.45 |
| `REPRINT` | 711 | 10,802 | 11 | 15.19 | 425 | 688 | 18 | 5 | 0 | 1.50 |
| `CONFERENCE_PROCEEDINGS` | 582 | 186,049 | 270 | 319.67 | 1,300 | 41 | 42 | 387 | 112 | 27.25 |
| `THESIS_DISSERTATION` | 533 | 81,257 | 137 | 152.45 | 661 | 31 | 124 | 375 | 3 | 4.29 |
| `BOOK` | 80 | 15,498 | 137.5 | 193.72 | 937 | 26 | 9 | 37 | 8 | 2.43 |
| `CONTRIBUTION_TO_LARGER_WORK` | 72 | 1,700 | 21.5 | 23.61 | 70 | 67 | 5 | 0 | 0 | 0.35 |
| `CONTRACTOR_OR_GRANTEE_REPORT` | 38 | 6,947 | 74 | 182.82 | 1,470 | 13 | 11 | 11 | 3 | 1.00 |
| `BOOK_CHAPTER` | 36 | 914 | 21 | 25.39 | 73 | 31 | 5 | 0 | 0 | 0.12 |
| `TECHNICAL_TRANSLATION` | 5 | 47 | 9 | 9.40 | 18 | 5 | 0 | 0 | 0 | 0.00 |
| `ACCEPTED_MANUSCRIPT` | 1 | 54 | 54 | 54.00 | 54 | 0 | 1 | 0 | 0 | 0.00 |

---

## 5. Per-Year Breakdown (1950–1980 — PDFs & OCR)

| Year | PDFs | Total Pages | Median | Mean | Max | `<50` | `50–100` | `101–500` | `>500` | PDF GiB | OCR `.md` | Missing OCR | Zero-Marker `.md` | Failed Pages (files) | OCR MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1950 | 748 | 30,498 | 34 | 40.77 | 267 | 539 | 179 | 30 | 0 | 7.72 | 748 | 0 | 748 | 0 (0) | 37.33 |
| 1951 | 895 | 37,054 | 34 | 41.40 | 1,487 | 680 | 187 | 27 | 1 | 9.30 | 895 | 0 | 895 | 0 (0) | 49.63 |
| 1952 | 890 | 37,131 | 34 | 41.72 | 1,419 | 689 | 174 | 26 | 1 | 10.40 | 890 | 0 | 889 | 0 (0) | 46.78 |
| 1953 | 883 | 38,083 | 35 | 43.13 | 632 | 656 | 196 | 27 | 4 | 9.14 | 883 | 0 | 688 | 0 (0) | 43.11 |
| 1954 | 877 | 35,343 | 33 | 40.30 | 378 | 679 | 163 | 35 | 0 | 9.16 | 875 | 2 | 0 | 0 (0) | 41.05 |
| 1955 | 876 | 38,663 | 34 | 44.14 | 1,202 | 658 | 170 | 45 | 3 | 10.16 | 873 | 3 | 0 | 0 (0) | 45.34 |
| 1956 | 914 | 42,524 | 35 | 46.53 | 439 | 663 | 200 | 51 | 0 | 11.62 | 907 | 7 | 0 | 0 (0) | 50.13 |
| 1957 | 862 | 38,670 | 34 | 44.86 | 955 | 638 | 184 | 38 | 2 | 10.84 | 853 | 9 | 0 | 0 (0) | 45.55 |
| 1958 | 734 | 33,470 | 36 | 45.60 | 641 | 513 | 179 | 40 | 2 | 8.92 | 731 | 3 | 0 | 0 (0) | 37.65 |
| 1959 | 443 | 22,007 | 34 | 49.68 | 1,470 | 321 | 93 | 28 | 1 | 2.57 | 438 | 5 | 0 | 0 (0) | 28.39 |
| 1960 | 394 | 16,667 | 26 | 42.30 | 708 | 316 | 54 | 22 | 2 | 1.78 | 389 | 5 | 0 | 0 (0) | 18.82 |
| 1961 | 543 | 23,056 | 33 | 42.46 | 446 | 404 | 108 | 31 | 0 | 2.93 | 543 | 0 | 0 | 0 (0) | 28.37 |
| 1962 | 578 | 35,518 | 29 | 61.45 | 896 | 400 | 98 | 73 | 7 | 4.71 | 578 | 0 | 0 | 0 (0) | 53.66 |
| 1963 | 996 | 77,957 | 33 | 78.27 | 3,580 | 659 | 172 | 141 | 24 | 11.89 | 996 | 0 | 0 | 0 (0) | 165.57 |
| 1964 | 2,159 | 116,445 | 27 | 53.93 | 986 | 1,522 | 328 | 300 | 9 | 13.84 | 2,159 | 0 | 0 | 0 (0) | 147.37 |
| 1965 | 4,744 | 327,833 | 35 | 69.10 | 1,353 | 2,902 | 936 | 849 | 57 | 37.35 | 4,744 | 0 | 0 | 80 (4) | 470.07 |
| 1966 | 5,762 | 374,763 | 35 | 65.04 | 1,028 | 3,607 | 1,074 | 1,039 | 42 | 42.77 | 5,762 | 0 | 0 | 31 (1) | 531.22 |
| 1967 | 5,077 | 320,138 | 32 | 63.06 | 935 | 3,267 | 863 | 921 | 26 | 39.68 | 5,077 | 0 | 0 | 0 (0) | 417.72 |
| 1968 | 5,797 | 384,553 | 36 | 66.34 | 1,149 | 3,570 | 1,083 | 1,103 | 41 | 56.49 | 5,797 | 0 | 0 | 18 (2) | 513.17 |
| 1969 | 5,567 | 377,409 | 36 | 67.79 | 1,235 | 3,395 | 1,066 | 1,059 | 47 | 54.39 | 5,567 | 0 | 0 | 158 (6) | 490.31 |
| 1970 | 5,555 | 408,474 | 38 | 73.53 | 1,106 | 3,219 | 1,081 | 1,195 | 60 | 44.22 | 5,553 | 2 | 5 | 0 (0) | 529.18 |
| 1971 | 5,317 | 436,469 | 41 | 82.09 | 1,210 | 2,971 | 1,037 | 1,228 | 81 | 43.81 | 5,316 | 1 | 0 | 0 (0) | 558.34 |
| 1972 | 6,337 | 469,664 | 32 | 74.11 | 1,410 | 3,900 | 1,028 | 1,307 | 102 | 36.88 | 6,335 | 2 | 0 | 0 (0) | 592.09 |
| 1973 | 6,325 | 433,970 | 28 | 68.61 | 1,774 | 4,065 | 948 | 1,233 | 79 | 33.75 | 6,324 | 1 | 0 | 0 (0) | 555.79 |
| 1974 | 5,481 | 432,098 | 36 | 78.84 | 1,193 | 3,237 | 1,000 | 1,152 | 92 | 31.80 | 5,481 | 0 | 0 | 0 (0) | 545.53 |
| 1975 | 5,463 | 485,974 | 39 | 88.96 | 3,460 | 3,096 | 968 | 1,253 | 146 | 49.69 | 5,463 | 0 | 0 | 0 (0) | 662.00 |
| 1976 | 4,594 | 427,637 | 44 | 93.09 | 1,540 | 2,456 | 896 | 1,120 | 122 | 43.69 | 4,594 | 0 | 0 | 0 (0) | 573.37 |
| 1977 | 4,307 | 350,415 | 42 | 81.36 | 1,425 | 2,401 | 809 | 1,046 | 51 | 38.92 | 4,306 | 1 | 0 | 0 (0) | 466.69 |
| 1978 | 4,204 | 339,085 | 40 | 80.66 | 2,483 | 2,368 | 815 | 961 | 60 | 38.53 | 4,203 | 1 | 0 | 0 (0) | 460.24 |
| 1979 | 4,175 | 339,378 | 40 | 81.29 | 1,096 | 2,339 | 831 | 953 | 52 | 28.32 | 4,175 | 0 | 0 | 0 (0) | 477.27 |
| 1980 | 4,780 | 339,314 | 31 | 70.99 | 1,300 | 2,979 | 765 | 991 | 45 | 29.24 | 4,780 | 0 | 0 | 0 (0) | 454.72 |
| **Total** | **96,277** | **6,870,260** | **35** | **71.36** | **3,580** | **59,109** | **17,685** | **18,324** | **1,159** | **774.47** | **96,235** | **42** | **3,225** | **287 (13)** | **9,136.4** |

---

## 6. Key Planning Implications (Updates for `MASTER_PLAN.md`)

1. **OCR Markdown is 8.92 GiB, not ~6 GB** — still fits easily in a single CPU-only Loop 1 pass over flat files.
2. **Short papers dominate, long Contractor Reports are substantial:** 61.4% of the corpus (`59,109` docs) is under 50 pages and needs no RAG stack at all; 20.2% (`19,483` docs, mostly `CONTRACTOR_REPORT` and `SPECIAL_PUBLICATION`) is over 100 pages, directly motivating the optional ephemeral `DocumentService`/RAGFlow workbench in Loop 2.
3. **Unanchored legacy OCR is sharply localized:** All `3,225` zero-marker `.md` files sit in **1950–1953** (`3,220` files) plus `5` files in **1970**. Every anchored file (`93,010 / 93,010`) matches its physical PDF page count exactly.
4. **OCR campaign is 99.96% complete:** Only `42` valid PDFs lack an OCR `.md` file (`34` in 1954–1960, `8` in 1970–1978), and only `13` files contain `<!-- p=N OCR failed -->` placeholders (`287` pages total out of 6.87M).

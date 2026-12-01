# SmartPantry AI — Third-Party Notices and Attribution

## Overview

SmartPantry AI incorporates third-party software, external APIs, publicly available datasets, reference materials, and visual resources.

This document acknowledges these resources, identifies applicable licenses and usage terms, and records relevant attribution requirements.

Third-party resources remain subject to their respective licenses, copyrights, and terms of use. Their inclusion does not imply ownership, endorsement, or affiliation with SmartPantry AI.

## 1. External Data Sources and APIs

### 1.1 Open Food Facts

**Purpose:** Barcode-based food product identification and product metadata retrieval.

**Provider:** Open Food Facts

**Licensing:**

- Open Database License (ODbL) v1.0.
- Database Contents License (DbCL) v1.0.
- Creative Commons Attribution-ShareAlike (CC BY-SA) for applicable product images.

**Attribution:** Product information provided by Open Food Facts contributors.

**Implementation:**

SmartPantry AI uses the Open Food Facts API to retrieve available product information associated with scanned or manually entered barcodes. Users review and confirm retrieved information before saving products to their pantry.

**Data handling:**

SmartPantry AI maintains authenticated user pantry records containing inventory information and associated product metadata. Applicable attribution, database licensing, and share-alike obligations must be considered when storing, combining, or redistributing Open Food Facts data.

Private user inventory information is not intended for public distribution.

**Official resources:**

- [Open Food Facts](https://world.openfoodfacts.org/)
- [Terms of Use](https://world.openfoodfacts.org/terms-of-use)
- [API Licensing Documentation](https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/tutorials/license-be-on-the-legal-side/)
- [Open Database License v1.0](https://opendatacommons.org/licenses/odbl/1-0/)
- [Database Contents License v1.0](https://opendatacommons.org/licenses/dbcl/1-0/)

#### Implementation and Licensing Review

**Review date:** November 30, 2026

**Implemented safeguards:**

- Custom User-Agent identifying SmartPantry AI.
- HTTPS API requests with timeout and error handling.
- Visible attribution and ODbL license links in product identification results and confirmation forms.
- User confirmation before saving identified products.
- Individual barcode lookups rather than bulk database imports.
- No retrieval or storage of Open Food Facts product images.

**Data persistence:**

SmartPantry AI stores confirmed product names, retrieved brand information, and decoded barcodes alongside user-provided pantry information in authenticated Supabase records.

Product categories and package quantities retrieved from Open Food Facts are not persisted through the barcode confirmation workflow.

**Outstanding considerations:**

- Persistent product-source attribution within stored pantry records.
- Assessment of ODbL share-alike obligations for retained product metadata.
- Explicit API rate-limit enforcement.
- Evaluation of separating externally sourced product metadata from private user inventory records.

These considerations remain open for further review. This documentation does not constitute a determination of full licensing compliance.

### 1.2 Spoonacular Food API

**Purpose:** Recipe discovery, ingredient-based recommendations, and detailed recipe information.

**Provider:** Spoonacular

**Licensing:** Subject to Spoonacular API Terms of Use and applicable subscription conditions.

**Current subscription:** Free API plan.

**Attribution:**

SmartPantry AI acknowledges Spoonacular as its recipe data provider and displays original recipe source information, applicable license information, and original recipe links when available.

**Implementation:**

Spoonacular provides recipe content. SmartPantry AI independently implements ingredient matching, pantry coverage calculations, expiration-based scoring, recall-aware filtering, storage eligibility checks, and weighted recipe ranking.

**Implemented safeguards:**

- API credentials managed through environment variables.
- HTTPS requests with timeout and error handling.
- API response structure validation.
- Original recipe source attribution.
- Original recipe links when available.
- Recipe license information when provided.
- Explicit Spoonacular API acknowledgment.
- Recipe images referenced through returned URLs.

**Data handling:**

The current prototype temporarily retains recipe search results and selected recipe details within individual Streamlit sessions to support interactive functionality and reduce repeated API requests.

The reviewed recipe workflow does not maintain a permanent recipe database or store recipe content in Supabase.

**Outstanding licensing considerations:**

- Review and resolution of session-level caching restrictions.
- Verification of permissions for displaying and retaining third-party recipe content.
- Evaluation of appropriate API subscription and commercial licensing arrangements.
- Review of API rate-limit enforcement.

These items remain unresolved and require further assessment before continued live operation and commercial release. Attribution alone does not establish full compliance with the provider's terms.

**Official resources:**

- [Spoonacular Food API](https://spoonacular.com/food-api)
- [API Terms of Use](https://spoonacular.com/food-api/terms)
- [API Documentation](https://spoonacular.com/food-api/docs)
- [API Pricing](https://spoonacular.com/food-api/pricing)

### 1.3 USDA FSIS FoodKeeper

**Purpose:** Reference-based food storage guidance and supported storage reminder calculations.

**Provider:** United States Department of Agriculture, Food Safety and Inspection Service (USDA FSIS).

**License:** Creative Commons CC0 1.0 Universal Public Domain Dedication.

**Repository files:**

- `data/processed/FoodKeeper-Data.xls`
- `data/raw/foodkeeper_produce_dairy_shelf_life.csv`
- `data/processed/foodkeeper_produce_dairy_shelf_life_clean.csv`

**Data processing:**

SmartPantry AI selects and standardizes relevant FoodKeeper records while preserving original source identifiers, storage duration ranges, calculation bases, and applicable food conditions.

Missing numerical durations and unsupported calculation bases are preserved rather than estimated.

The processed dataset contains 17 reference records and 11 standardized columns.

**Official resources:**

- [USDA FoodKeeper Dataset](https://catalog.data.gov/dataset/fsis-foodkeeper-data)
- [Original English Dataset](https://www.fsis.usda.gov/shared/data/EN/FoodKeeper-Data.xls)
- [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)

### 1.4 FoodSafety.gov Cold Food Storage Chart

**Purpose:** Supplemental storage guidance for supported foods and storage conditions.

**Provider:** FoodSafety.gov, United States federal government.

**Repository files:**

- `data/raw/storage_rules_raw.csv`
- `data/processed/storage_rules_clean.csv`

**Data processing:**

Selected storage reference records were manually transcribed and standardized. The processed dataset preserves original source information, storage conditions, duration ranges, retrieval dates, and condition-review requirements.

**Licensing considerations:**

The dataset originates from a federal government reference publication. Original source attribution is maintained. Source-specific reuse conditions and any applicable third-party rights remain subject to verification.

**Official resource:**

- [Cold Food Storage Chart](https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts)

### 1.5 Pacific Northwest Extension Publication PNW 612

**Purpose:** Supplementary food storage and quality reference guidance.

**Publication:** Storing Food for Safety and Quality (PNW 612).

**Publishing organizations:**

- University of Idaho Extension
- Oregon State University Extension Service
- Washington State University Extension

**Repository file:**

- `data/processed/osu_extension_storage_rules_15.csv`

**Data processing:**

The dataset contains 15 manually transcribed reference records from Table 3, pages 18–19 of the source publication.

Records preserve source identifiers, publication information, food names, storage temperatures, original duration ranges, standardized durations, and condition-review requirements.

These records describe approximate storage durations for maintaining quality. They are not treated as guaranteed food safety deadlines or independently sufficient sources for automatic expiration calculations.

**Copyright and reuse:**

Pacific Northwest Extension publications provide permission to reprint written material with publication credit, subject to restrictions against commercial product endorsement.

The original publication retains its copyright. SmartPantry AI does not claim ownership of the original publication or imply endorsement by the participating universities.

The specific revision and applicable reuse conditions should be confirmed before expanded commercial redistribution.

**Official resources:**

- [Storing Food for Safety and Quality](https://extension.oregonstate.edu/catalog/pub/pnw-612-storing-food-safety-quality)
- [Original Reference Publication Used](https://extension.oregonstate.edu/sites/default/files/documents/pnw612.pdf)

### Storage Reference Disclaimer

SmartPantry AI uses external storage references to support informed household food management decisions.

Storage recommendations are conditional guidance, not guarantees of freshness, quality, or safety.

SmartPantry AI does not imply endorsement, certification, or approval by any contributing government agency or university.

### 1.6 FDA Food Recall Enforcement Data

**Purpose:** Food recall retrieval, product screening, and potential recall matching.

**Provider:** United States Food and Drug Administration (FDA), through openFDA.

**License:** Creative Commons CC0 1.0 Universal, except where otherwise identified by the provider.

**Implementation:**

SmartPantry AI retrieves food recall enforcement records and independently implements product-name matching, product identifier comparison, recall classification, and pantry screening logic.

Available product descriptions, brands, UPCs, lot codes, recall classifications, and recall status information support the screening process.

**Attribution:**

Data provided by the U.S. Food and Drug Administration through openFDA.

**Usage considerations:**

- API access remains subject to openFDA Terms of Service.
- Third-party material may be subject to separate rights.
- Recall records may be incomplete, delayed, or updated.
- A screening result does not establish that a product is safe.
- API usage limits must be respected.

**Official resources:**

- [openFDA](https://open.fda.gov/)
- [Food Enforcement API](https://open.fda.gov/apis/food/enforcement/)
- [Data Licensing](https://open.fda.gov/license/)
- [Terms of Service](https://open.fda.gov/terms/)

### 1.7 USDA FSIS Recalls and Public Health Alerts

**Purpose:** Retrieval and screening of meat, poultry, and other applicable USDA-regulated food recall information.

**Provider:** United States Department of Agriculture, Food Safety and Inspection Service (USDA FSIS).

**Implementation:**

SmartPantry AI retrieves publicly available recall information and incorporates relevant records into its independent pantry screening workflow.

Potential matches are presented for user review and comparison against official recall information.

**Licensing considerations:**

Recall information originates from a federal government agency. Government-authored material is generally public domain under United States copyright law, while applicable third-party materials may retain separate rights.

Source-specific reuse conditions remain subject to verification.

**Official resource:**

- [USDA FSIS Recalls and Public Health Alerts](https://www.fsis.usda.gov/recalls)

### 1.8 USDA FoodData Central

**Purpose:** Research and evaluation of an additional branded food product lookup source.

**Provider:** United States Department of Agriculture, Agricultural Research Service (USDA ARS).

**License:** Creative Commons CC0 1.0 Universal.

**Research and evaluation:**

During Phase 5, SmartPantry AI evaluated the USDA Global Branded Food Products Database as a potential supplementary product information source.

Research included:

- Branded food product searches.
- UPC-A and GTIN-14 identifier comparisons.
- Product-name and brand verification.
- Potential barcode normalization strategies.
- Evaluation of a supplementary product lookup workflow.

**Implementation status:**

Research and API evaluation completed. Production integration remains a future development objective.

FoodData Central is not currently an active data provider within the deployed SmartPantry AI barcode lookup workflow.

**Official resources:**

- [USDA FoodData Central](https://fdc.nal.usda.gov/)
- [API Guide and Licensing](https://fdc.nal.usda.gov/api-guide/)

### Recall Information Disclaimer

SmartPantry AI provides informational recall screening assistance. Screening results are not a substitute for official recall notices, product-label verification, or guidance from regulatory authorities.

The absence of a detected recall does not guarantee product safety.

SmartPantry AI is not affiliated with, certified by, or endorsed by the FDA or USDA.

## 2. Software Dependencies and Frameworks

SmartPantry AI uses third-party software libraries declared in `requirements.txt`. These dependencies remain subject to their respective licenses, copyright notices, and redistribution requirements.

### 2.1 Python Dependencies

| Dependency | Purpose | Primary License |
|---|---|---|
| Streamlit | Application interface | Apache 2.0 |
| Requests | HTTP and API requests | Apache 2.0 |
| python-dotenv | Environment variable management | BSD-3-Clause |
| OpenAI Python SDK | AI service integration | Apache 2.0 |
| pytest | Automated testing | MIT |
| opencv-contrib-python-headless | Barcode detection and image processing | Apache 2.0 / MIT |
| Matplotlib | Data visualization | Matplotlib License (PSF-based) |
| Pillow | Image processing | MIT-CMU |
| Supabase Python SDK | Database and authentication integration | MIT |
| pandas | Data processing and analysis | BSD-3-Clause |
| NumPy | Numerical processing | BSD-3-Clause |
| xlrd | Excel dataset processing | BSD-style |
| tzdata | Time zone reference data | Apache 2.0 |

The licenses listed represent the primary upstream licensing arrangements. Individual installed versions, bundled binaries, and transitive dependencies may include additional licensing requirements.

OpenCV distributions may include separately licensed components, including FFmpeg.

SmartPantry AI does not claim ownership of these third-party libraries.

A complete version-specific dependency and redistribution audit remains a future release requirement.

### 2.2 Python Runtime

**License:** Python Software Foundation License.

**Purpose:** Primary programming language and application execution environment.

**Official resource:** [Python Licensing](https://docs.python.org/3/license.html)

### 2.3 Database Technologies

**PostgreSQL**

- Purpose: Persistent relational database infrastructure through Supabase.
- License: PostgreSQL License.
- Official resource: [PostgreSQL License](https://www.postgresql.org/about/licence/)

**SQLite**

- Purpose: Earlier local pantry database implementation retained within the project.
- License: Public domain.
- Official resource: [SQLite Copyright](https://www.sqlite.org/copyright.html)

## 3. External Technology Services

Open-source client libraries do not replace or supersede the contractual terms governing associated hosted services.

### 3.1 OpenAI API

**Provider:** OpenAI.

**Purpose:**

- AI-powered food image recognition.
- Mochi conversational assistance.
- Natural-language interpretation of supported pantry commands.
- Contextual food and recipe assistance.

**Implementation:**

SmartPantry AI integrates pretrained AI models through the OpenAI API. The project does not claim ownership of the underlying models or represent them as independently trained models.

API credentials are managed through environment variables.

AI-generated outputs remain subject to validation, application safeguards, and applicable service terms.

**Official resources:**

- [OpenAI Services Agreement](https://openai.com/policies/services-agreement/)
- [OpenAI Service Terms](https://openai.com/policies/service-terms/)
- [OpenAI Usage Policies](https://openai.com/policies/usage-policies/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)

### 3.2 Supabase

**Purpose:**

- User authentication.
- PostgreSQL database hosting.
- Persistent pantry inventory management.
- User-specific data access.

The hosted Supabase platform remains subject to its applicable service terms, subscription conditions, and usage limits.

The open-source client SDK is governed separately by its software license.

**Official resources:**

- [Supabase Terms of Service](https://supabase.com/terms)
- [Supabase Privacy Policy](https://supabase.com/privacy)
- [Supabase Python SDK](https://github.com/supabase/supabase-py)

### 3.3 Streamlit

**Purpose:** Application interface development and hosted prototype deployment.

The Streamlit framework is distributed under the Apache 2.0 License. Streamlit Community Cloud hosting remains subject to separate service conditions.

**Official resources:**

- [Streamlit Framework](https://github.com/streamlit/streamlit)
- [Streamlit Community Cloud](https://streamlit.io/cloud)
- [Streamlit Terms of Use](https://streamlit.io/terms-of-use)

## 4. Typography and Visual Assets

### 4.1 DynaPuff

**Purpose:** Application headings and visual identity.

**License:** SIL Open Font License, Version 1.1.

**Distribution:** Google Fonts.

**Official resources:**

- [DynaPuff](https://fonts.google.com/specimen/DynaPuff)
- [Font License](https://github.com/google/fonts/blob/main/ofl/dynapuff/OFL.txt)

### 4.2 Nunito

**Purpose:** Application body text and interface typography.

**License:** SIL Open Font License, Version 1.1.

**Distribution:** Google Fonts.

**Official resources:**

- [Nunito](https://fonts.google.com/specimen/Nunito)
- [Font License](https://github.com/googlefonts/nunito/blob/main/OFL.txt)

### Font Implementation

Both typefaces are referenced through Google Fonts using the Streamlit theme configuration.

The original font software remains subject to its respective license. SmartPantry AI does not claim ownership of either typeface.

## 5. Third-Party Rights and Review Status

Third-party software, datasets, services, fonts, and other resources retain their respective ownership and licensing conditions.

Their inclusion in SmartPantry AI does not imply that they are owned by the project or that their providers endorse the application.

This document records source attribution, identified licensing conditions, implementation details, and outstanding review requirements as of November 30, 2026.

It is not a certification of complete legal compliance or commercial release readiness.

### 4.3 Mochi Character Artwork

**Purpose:** Visual identity and representation of SmartPantry AI's conversational assistant.

**Repository assets:**

- `assets/mochi_avatar.png`
- `assets/mochi_avatar_transparent.png`

**Reported creation method:** AI-generated artwork using OpenAI's ChatGPT image generation capabilities.

**Usage rights:**

OpenAI's Terms of Use address ownership of generated outputs between OpenAI and the user, subject to applicable law and contractual conditions.

SmartPantry AI uses the Mochi artwork as part of its application identity.

**Review status:**

Original generation records and asset provenance remain subject to confirmation. No claim of exclusive copyright protection or trademark registration is made.

**Official resource:**

- [OpenAI Terms of Use](https://openai.com/policies/terms-of-use/)

## 6. SmartPantry AI Project Rights

SmartPantry AI was developed as a collaborative academic capstone project at Houston City College during the Fall 2026 semester.

### 6.1 Project Contributions

Project contributions are documented through:

- GitHub commit history.
- Development branches and pull requests.
- Project documentation.
- Research and testing notebooks.
- Individual contributor acknowledgments.
- Technical implementation and integration records.

### 6.2 Source Code and Intellectual Property

Public availability of the SmartPantry AI repository does not constitute a general open-source license.

Rights in original project contributions remain with their respective lawful rights holders, subject to applicable law, institutional policies, and contributor agreements.

Third-party resources remain governed by their respective licenses and terms.

### 6.3 Future Development and Commercialization

Before commercial release, additional review will address:

- Project ownership and contributor rights.
- Institutional intellectual property policies.
- Appropriate source code licensing.
- Third-party API and dataset licensing requirements.
- Brand and visual asset protection.
- Privacy and data protection requirements.
- Commercial deployment agreements.

### 6.4 Reservation of Rights

Except where expressly permitted by applicable licenses, platform terms, or law, no additional permission to reproduce, modify, redistribute, or commercially exploit original SmartPantry AI project materials is granted by this notice.


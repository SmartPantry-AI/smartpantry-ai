# Processed Storage Reference Data

This directory contains source reference materials and standardized storage datasets supporting SmartPantry AI's food storage guidance functionality.

## Datasets

### FoodKeeper-Data.xls

- Original USDA FSIS FoodKeeper reference workbook.
- Preserved for source verification and reference record traceability.

### foodkeeper_produce_dairy_shelf_life_clean.csv

- Contains 17 standardized FoodKeeper reference records.
- Includes 11 columns covering food names, categories, storage durations, calculation bases, source identifiers, notes, and required food conditions.
- Supports applicable storage guidance and source-based reminder calculations.
- Preserves missing numerical durations rather than estimating them.
- Retains source-specific conditions and limitations.

### storage_rules_clean.csv

- Contains standardized reference records from the FoodSafety.gov Cold Food Storage Chart.
- Preserves original source references, storage conditions, duration ranges, and retrieval information.
- Supports applicable supplemental storage guidance.
- Retains condition-review requirements and prototype support indicators.

### osu_extension_storage_rules_15.csv

- Contains 15 supplementary storage reference records.
- Includes 19 columns preserving publication details, source identifiers, storage temperatures, duration ranges, and extraction methodology.
- Derived from Table 3, pages 18–19 of Storing Food for Safety and Quality (PNW 612).
- Provides approximate storage guidance for maintaining food quality.
- Does not independently establish automatic expiration dates.

## Data Sources

- [USDA FSIS FoodKeeper](https://www.fsis.usda.gov/shared/data/EN/FoodKeeper-Data.xls)
- [FoodSafety.gov Cold Food Storage Chart](https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts)
- [Pacific Northwest Extension PNW 612](https://extension.oregonstate.edu/sites/default/files/documents/pnw612.pdf)

## Validation and Integration

Storage reference datasets support the functionality implemented in `modules/storage_guidance.py`.

SmartPantry AI evaluates applicable storage recommendations using available information, including:

- Food identification and classification.
- Storage location.
- Preparation state.
- Package state.
- Applicable calculation start dates.
- Source-specific conditions.

Automatic storage reminders are calculated only when supported by the implemented rules and available information.

Unsupported or insufficiently documented conditions remain unknown rather than being assigned estimated expiration dates.

Storage guidance does not guarantee food freshness, quality, or safety.

**We don't guess dates we can't source.**

## Licensing and Attribution

Detailed source attribution, licensing conditions, and outstanding review requirements are documented in [Third-Party Notices and Attribution](../../THIRD_PARTY_NOTICES.md).

**Project status:** Fall 2026, Phase 5.


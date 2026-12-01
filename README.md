# 🥫 SmartPantry AI

**Your Intelligent Pantry & Kitchen Companion**

*Smarter choices. Less waste. More possibilities.*

SmartPantry AI is an AI-powered household food management application designed to help users organize their pantry, reduce food waste, improve food safety awareness, and discover meals using ingredients they already have.

The application brings together intelligent food identification, persistent pantry management, source-based storage guidance, food recall screening, personalized recipe recommendations, and **Mochi**, an interactive AI kitchen companion.

Built with Python and Streamlit, SmartPantry AI integrates artificial intelligence, external food data sources, and Supabase cloud infrastructure into a unified kitchen management experience.

Developed as a collaborative Applied AI & Robotics capstone project at Houston City College.

> **Project Status:** Phase 5 | Advanced Integration, Food Safety, Testing, and User Experience Refinement
>
> **Development Stage:** Functional, integrated prototype with completed Phase 5 automated testing and visual validation, ready for capstone presentation.
>
> **Automated Testing:** 471 tests passed, 3 subtests passed, zero failures in the latest development test run.

---

## 🌐 Live Application

**[🚀 Launch SmartPantry AI](https://smartpantry-ai-demo.streamlit.app/)**

SmartPantry AI is deployed through Streamlit Community Cloud, providing an interactive environment for exploring its integrated food management features.

### Explore SmartPantry

- 🏠 **Home:** Your personalized kitchen dashboard.
- 🥕 **My Pantry:** Organize ingredients and manage household inventory.
- 📷 **Scan Food:** Identify food through barcode scanning or AI image recognition.
- 🧊 **Food Safety:** Explore storage recommendations and food recall screening.
- 🍳 **Recipes:** Discover meals using eligible pantry ingredients.
- 🍡 **Mochi AI:** Your conversational kitchen companion.

Personalized pantry management requires an authenticated user account.

The hosted application is an academic prototype. External service availability, API usage limits, and ongoing development may affect feature availability.

---

## 🎯 Project Goal

SmartPantry AI aims to simplify household food management, reduce avoidable food waste, improve food safety awareness, and help users make better use of ingredients they already have.

Rather than functioning solely as an inventory tracker, SmartPantry AI connects food identification, storage guidance, recall screening, and meal planning within a single intelligent application.

### Core Workflow

**Identify → Verify → Organize → Monitor → Screen → Recommend**

| Stage | Functionality |
|---|---|
| Identify | Recognize food through barcode scanning, AI image recognition, manual entry, or Mochi. |
| Verify | Review and confirm ingredient information before saving. |
| Organize | Maintain personalized, persistent pantry records with individual batch information. |
| Monitor | Provide source-based storage guidance and use-soon reminders when sufficient information is available. |
| Screen | Evaluate pantry items against retrieved food recall records and identify potential concerns. |
| Recommend | Discover recipes using eligible pantry ingredients, ingredient coverage, and supported use-soon priorities. |

### Food Safety by Design

SmartPantry AI prioritizes responsible recommendations through source-based storage guidance, recall-screening safeguards, user confirmation, and transparent handling of incomplete information.

**We don't guess dates we can't source.**

When reliable information is unavailable, the application communicates uncertainty rather than presenting unsupported expiration dates or food safety assurances.

### Application Navigation

| Page | Purpose |
|---|---|
| 🏠 Home | Kitchen dashboard, inventory overview, quick navigation, and Mochi assistance. |
| 🥕 My Pantry | Manage saved ingredients, quantities, storage information, and individual batches. |
| 📷 Scan Food | Identify food through barcode scanning or AI-powered image recognition. |
| 🧊 Food Safety | Explore storage guidance and screen pantry inventory for potential recalls. |
| 🍳 Recipes | Discover, compare, and explore pantry-based recipe recommendations. |
| 🍡 Mochi AI | Interact with an AI kitchen companion for conversational assistance and pantry management. |

---

## 🚀 Current Features

### 1. Kitchen Dashboard 🏠

- Centralized overview of household pantry inventory.
- Inventory metrics displaying pantry entries and unique foods.
- Quick navigation to all six application pages.
- Compact pantry preview with ingredient-specific icons.
- Integrated access to Mochi AI.
- Consistent visual design throughout the application.

### 2. Intelligent Pantry Management 🥕

- Add ingredients through manual entry, barcode scanning, AI image recognition, or supported Mochi commands.
- Manage saved pantry items and quantities.
- Record purchase dates, expiration dates, preparation dates, and storage locations.
- Maintain product identifiers, including brand, UPC, and lot information when available.
- Group matching ingredients while preserving individual batch records.
- Display source-based storage guidance and use-soon indicators.
- Maintain persistent, user-specific inventory through Supabase.

### 3. Barcode Scanning & Product Identification 📷

SmartPantry combines barcode image processing with external product information retrieval.

**Integrated technologies and sources:**

- OpenCV for barcode image processing.
- Open Food Facts for product identification.

**Supported functionality:**

- Upload and process barcode images.
- Retrieve available product names, brands, and product information.
- Review retrieved product information before saving.
- Preserve available product identifiers for subsequent recall screening.

Product identification depends on barcode readability and external database coverage. Missing product information is not fabricated.

**Phase 5 Research & Evaluation**

USDA FoodData Central's Global Branded Food Products Database was evaluated as a potential supplementary product information source.

Research included live API testing, UPC-A and GTIN-14 comparisons, and barcode normalization requirements.

Integration was conditionally deferred to prioritize application stability and presentation readiness. Open Food Facts remains the current implemented product identification source.

### 4. AI-Powered Food Image Recognition 🧠

SmartPantry uses a pretrained OpenAI vision-capable model to identify food from uploaded images.

- Recognize food items through AI-assisted image analysis.
- Present identified ingredients for user review.
- Allow users to confirm or correct identification results.
- Add confirmed ingredients to persistent pantry inventory.
- Handle invalid inputs and unavailable AI services.

During documented image recognition evaluation, the model correctly identified all 25 food images in the selected baseline and challenging test sets.

These observed results do not establish universal model accuracy. User verification remains an important part of the identification workflow.

### 5. Mochi AI Kitchen Companion 🍡

Mochi provides conversational assistance through a dedicated interface and the Home dashboard.

**Supported capabilities:**

- Interpret supported natural-language pantry addition requests and conversational purchase statements, such as "I bought 3 apples today."
- Recognize explicitly counted food items without requiring users to specify a measurement unit.
- Extract ingredient names, quantities, and measurement units.
- Request user confirmation before modifying pantry inventory.
- Retrieve and display saved pantry inventory.
- Maintain conversational context.
- Provide food storage information and general kitchen assistance.
- Suggest meal ideas and cooking instructions.
- Provide pantry-use recommendations through a dedicated safety-aware recommendation workflow.

Mochi's pantry recommendation workflow incorporates available recall-screening results and supported storage priorities.

General conversational suggestions are distinct from the structured, safety-aware recipe recommendation system.

Mochi does not replace professional food safety guidance or guarantee the safety of an ingredient.

### 6. Source-Based Food Storage Guidance 🧊

SmartPantry incorporates food storage reference information from:

- USDA FoodKeeper
- FoodSafety.gov
- Oregon State University Extension

**Supported functionality:**

- Ingredient-specific storage recommendations.
- Storage-location-aware guidance where supported.
- Purchase-date-based storage calculations.
- Supported preparation-date rules for applicable leftovers.
- User-entered expiration date tracking.
- Ingredient aliases and normalized food-name matching.
- Use-soon reminders and priority indicators.
- Transparent identification of unavailable or unsupported guidance.

Storage recommendations depend on the available ingredient information, storage location, relevant dates, and applicable reference rules.

**We don't guess dates we can't source.**

Use-soon reminders are informational estimates and must not be interpreted as guaranteed food safety expiration dates.

### 7. Food Recall Screening & Safety Safeguards 🛡️

SmartPantry retrieves available food recall information from FDA and USDA sources to support household food safety awareness.

**Supported functionality:**

- Screen saved pantry inventory against retrieved recall records.
- Evaluate product descriptions and available identifying information.
- Consider brand, UPC, and lot information when available.
- Distinguish potential recall matches from stronger identifying evidence.
- Present recall records requiring further user verification.
- Communicate incomplete screening and unavailable source information.
- Apply recall-related eligibility safeguards to structured pantry recommendations.
- Require acknowledgment of incomplete screening where applicable.

**Important safety principles:**

- A potential match is not necessarily a confirmed recall.
- No identified match does not establish that a product is safe.
- Incomplete screening must not be interpreted as successful clearance.
- Users should verify recall information against official notices and product packaging.

### 8. Intelligent Recipe Recommendations 🍳

SmartPantry integrates with the Spoonacular API to help users discover meals using eligible pantry ingredients.

**Recipe discovery and ranking:**

- Retrieve recipes using available pantry ingredients.
- Incorporate recall-screening safeguards into ingredient eligibility.
- Rank recipes using ingredient matching and supported use-soon priorities.
- Display estimated pantry ingredient coverage.
- Identify available and missing ingredients.
- Highlight ingredients approaching supported use-soon dates.
- Display eligible pantry batch information.

**Detailed recipe exploration:**

- Recipe images.
- Preparation and cooking time information, when provided.
- Serving information.
- Detailed ingredient lists and measurements.
- Step-by-step cooking instructions, when available.
- Recipe source attribution and licensing information, when available.
- Links to original recipes when provided.

Recipe details are retrieved on demand and evaluated against applicable pantry eligibility safeguards before display.

Cached recommendations and recipe details are invalidated when relevant pantry or screening information changes.

Ingredient coverage reflects name-based matching and does not guarantee sufficient ingredient quantities. Initial recommendation coverage may differ from the complete ingredient list retrieved during detailed recipe exploration.

Ingredients outside the user's pantry have not been screened by SmartPantry.

### 9. User Authentication & Persistent Cloud Storage 🔐

SmartPantry uses Supabase for authenticated pantry management.

- Email and password authentication.
- PostgreSQL cloud database.
- Persistent pantry records across application sessions.
- User-associated inventory records.
- Individual batch preservation.
- Row Level Security policies designed to restrict access to each user's records.

Separate test-user inventories and database persistence have been verified during development.

An earlier SQLite implementation is retained for development and testing. Supabase is the current backend for authenticated pantry storage.

### 10. Application Reliability & User Experience 🌿

Phase 5 development emphasizes reliability, responsible AI integration, and a cohesive user experience.

- Consistent visual identity across all six application pages.
- Custom pastel color palette with forest-green navigation and cream backgrounds.
- DynaPuff typography for headings and Nunito for readable body text, sourced through Google Fonts.
- Rounded cards, buttons, forms, and information panels.
- Improved navigation, visual hierarchy, and feature organization.
- Ingredient-specific icons and color-coded interface components.
- Guided food scanning workflow: Capture → Identify → Verify → Save.
- Contextual Mochi tips throughout supported application workflows.
- Improved pantry organization, storage forms, recipe presentation, and conversational interface.
- User confirmation before supported AI-driven pantry additions.
- Error handling for external service failures.
- Transparent communication of unavailable information.
- Automated unit, integration, and regression testing.
- Mocked external service testing to reduce unnecessary API calls.
- Controlled live application testing.

---

## 🧪 Testing & Quality Assurance

SmartPantry AI has undergone continuous testing throughout its development, including unit testing, integration testing, regression testing, controlled API testing, and collaborative live application validation.

### Phase 5 Automated Testing Results

| Metric | Result |
|---|---:|
| Automated tests passed | 471 |
| Subtests passed | 3 |
| Failed tests | 0 |
| Latest regression test date | November 30, 2026 |
| Tested Python environments | Python 3.12.10 and 3.14.3 |

The final Phase 5 regression suite completed successfully following the natural-language pantry addition improvements, interface refinements across all six application pages, and implementation of the DynaPuff and Nunito typography system.

All 471 automated tests and 3 subtests passed with zero failures.

### Testing Methodology

- **Unit testing:** Validate individual functions, input handling, calculations, and expected outputs.
- **Integration testing:** Verify interactions between application modules, external services, and pantry management components.
- **Regression testing:** Ensure new features and refinements do not disrupt previously verified functionality.
- **Mocked API testing:** Simulate external service responses without unnecessary API calls or associated costs.
- **Negative testing:** Evaluate invalid inputs, missing information, unsupported commands, and service failures.
- **Live application testing:** Verify selected workflows using actual application interfaces and external services.
- **Notebook evaluation:** Document development experiments, expected behavior, observed results, and limitations.

### Automated Test Coverage Areas

| Component | Validation Focus |
|---|---|
| Barcode identification | Barcode processing, product lookup, response validation, and error handling |
| AI image recognition | Input validation, recognition workflows, and error handling |
| Mochi AI | Conversation history, structured commands, input validation, and pantry confirmation |
| Pantry management | Inventory operations, grouping, quantities, and individual batch preservation |
| Storage guidance | Ingredient matching, supported storage rules, date calculations, and unavailable guidance |
| Recall screening | Product matching, identifying information, incomplete screening, and recommendation safeguards |
| Recipe recommendations | Ingredient matching, ranking, coverage calculations, and use-soon priorities |
| Detailed recipes | API response validation, ingredient eligibility, and recipe detail retrieval |
| Application state | Cache invalidation, pantry changes, and screening-dependent recommendations |
| Database integration | Authenticated pantry operations and persistent inventory workflows |

### AI Image Recognition Evaluation

A documented evaluation was conducted using baseline and challenging food images.

| Evaluation Group | Images | Correct Identifications |
|---|---:|---:|
| Baseline images | 5 | 5 |
| Challenging images | 20 | 20 |
| Total | 25 | 25 |

**Observed identification accuracy: 100% within this selected evaluation dataset.**

These results represent a limited evaluation of a pretrained OpenAI vision-capable model. They do not establish universal recognition accuracy or guarantee correct identification of unfamiliar food images.

Detailed results are available in [Image Recognition Test Results](tests/results/image_recognition_test_results.md).

### Confirmed Live Application Tests

| Component | Observed Result |
|---|---|
| Barcode scanning | Product identified and saved to pantry |
| Manual entry | Carrots successfully added |
| Image recognition | Spinach and tomato successfully recognized and saved |
| Mochi pantry addition | Ingredient added through a supported natural-language command |
| Mochi pantry retrieval | Saved inventory successfully displayed |
| Supabase persistence | Added items appeared in the database |
| User accounts | Separate test-user pantry records verified |
| FoodKeeper guidance | Supported storage reminders displayed |
| OSU Extension guidance | Supplementary storage information displayed |
| FoodSafety.gov guidance | Supported cooked meat or poultry reminder displayed |
| USDA recall screening | 50 records retrieved and screened during a Phase 4 test |
| FDA recall screening | 20 records retrieved and 10 potential product-name overlaps identified during a Phase 4 test |
| Spoonacular recommendations | Ranked recipes displayed with ingredient matches |
| Detailed recipe retrieval | Recipe ingredients, measurements, cooking instructions, serving information, and source attribution displayed |
| Mochi recipe assistance | Recipe suggested with missing ingredients and cooking instructions |

Recall counts represent individual observed test runs and may change as external recall data is updated.

### Responsible AI & Safety Validation

Testing also evaluates safeguards intended to prevent unsupported or misleading recommendations.

Key validation areas include:

- Preventing unsupported storage date calculations.
- Handling missing ingredient and product information.
- Distinguishing potential recall matches from stronger identifying evidence.
- Communicating incomplete recall screening.
- Applying recall-related ingredient eligibility safeguards.
- Requiring confirmation before supported AI-driven pantry additions.
- Invalidating cached recommendations when relevant pantry or screening information changes.
- Handling unavailable external services without presenting fabricated results.

### Collaborative Validation

Automated test development, technical debugging, and system integration testing were led by **Samira Gevara**, with collaborative live application testing, functional validation, and feedback provided by **Chrishandra, Hnin, and Mahdi**.

Research findings, documented observations, and testing feedback informed continued application improvements.

### Reproducing Automated Tests

From the project root, with the virtual environment activated and dependencies installed, run:

```bash
python -m pytest -q
```

Mocked external service tests are designed to reduce unnecessary live API usage. Some tests require placeholder environment variables to satisfy application configuration checks.

### Validation Status

SmartPantry AI remains a functional, integrated prototype. Automated testing provides evidence of verified behavior within defined test scenarios but does not guarantee universal accuracy, complete food safety coverage, or production readiness.

Final local visual verification was completed across all six application pages: Home, My Pantry, Scan Food, Food Safety, Recipes, and Mochi AI.

The final interface, navigation, typography, and visual consistency were reviewed successfully. Verification of the updated hosted application will follow the final merge into the main branch.

---

## ⚠️ Current Limitations

SmartPantry AI is a functional, integrated prototype. Although extensive testing has been conducted, several limitations remain.

| Area | Current Limitation |
|---|---|
| Barcode identification | Product identification depends on barcode readability and external database coverage. |
| Product information | Brand, UPC, lot information, and other product details may be incomplete or unavailable. |
| AI image recognition | Identification accuracy varies with image quality, food appearance, and model interpretation. |
| Mochi AI | Natural-language pantry commands are limited to supported operations and may require clarification. |
| Storage guidance | Recommendations depend on available reference data, storage conditions, and relevant dates. |
| Expiration estimates | Source-based use-soon dates are informational estimates, not guaranteed food safety expiration dates. |
| Recall screening | Screening is limited to retrieved records and available product identifiers. Potential matches require further verification. |
| Recipe recommendations | Ingredient matching does not guarantee sufficient quantities or complete ingredient compatibility. |
| Recipe details | Images, measurements, cooking instructions, and source information depend on external API availability. |
| External services | Certain features require valid credentials, network connectivity, and available third-party services. |
| Scalability | Production-scale performance, concurrent usage, and infrastructure costs require further evaluation. |

### Responsible Use

SmartPantry AI is intended to support informed household food management decisions. It does not certify food safety, replace official recall notices, or provide professional medical or nutritional advice.

When reliable information is unavailable, SmartPantry communicates uncertainty rather than fabricating results.

---

## 🔮 Future Development Roadmap

Future development will focus on expanding SmartPantry's capabilities while improving reliability, accessibility, scalability, and user experience.

### Short-Term Development

- Expand supported food names, ingredient aliases, and storage reference coverage.
- Integrate USDA FoodData Central's Global Branded Food Products Database as a supplementary product identification source.
- Implement barcode normalization to support UPC-A and GTIN-14 lookup formats.
- Develop a fallback lookup pipeline between Open Food Facts and USDA FoodData Central.
- Standardize product information across multiple data sources while preserving source attribution.
- Expand automated barcode testing to validate multi-source lookup reliability and error handling.
- Strengthen recall matching using additional product identifiers.
- Improve Mochi's natural-language understanding and supported pantry operations.
- Refine recipe ingredient matching and quantity awareness.
- Continue automated testing, accessibility improvements, and usability evaluation.

### Mid-Term Development

- Introduce personalized dietary preferences and recipe filters.
- Develop shopping list generation based on missing recipe ingredients.
- Introduce meal planning and weekly recipe organization.
- Expand pantry-use reminders and optional notifications.
- Develop household food usage and waste reduction analytics.
- Improve application responsiveness across desktop and mobile devices.

### Long-Term Development

- Develop a dedicated mobile application.
- Explore shared household pantry management.
- Investigate grocery retailer and digital receipt integrations.
- Explore intelligent grocery purchasing recommendations.
- Evaluate personalized recommendations based on user preferences and consumption patterns.
- Expand infrastructure for larger-scale deployment.
- Evaluate sustainable operating costs and potential commercialization opportunities.

### Development Philosophy

Future improvements will continue to prioritize:

- Responsible AI integration.
- Transparent, source-based recommendations.
- User privacy and data security.
- Food safety awareness.
- Reduction of avoidable household food waste.
- Reliable, accessible, and intuitive user experiences.

SmartPantry AI's long-term vision is to become an intelligent household food management platform that connects food organization, safety awareness, meal planning, and sustainable consumption.

---

## 👥 Team Contributions & Technical Ownership

SmartPantry AI was developed through collaborative research, technical development, testing, and documentation. Individual contributions reflect the work performed throughout the project's development phases rather than the initial assignment of roles.

### Samira Gevara | Team Lead, Lead Developer & System Integrator

- Project leadership, technical direction, and development coordination.
- Application architecture and end-to-end system integration.
- AI-powered food image recognition.
- Mochi AI assistant development and conversational pantry management.
- Spoonacular recipe integration, ingredient matching, and recommendation logic.
- Supabase authentication, database integration, and persistent pantry management.
- Barcode processing and product data integration refinement.
- Food storage guidance, date calculations, and reminder logic.
- Food recall matching, screening logic, and safety safeguards.
- Frontend development, UI/UX design, and application refinement.
- Automated test development, integration testing, debugging, and quality assurance.
- Master notebook development, deployment, and technical documentation.
- GitHub repository management and version control.

### Hnin Aung | Research, Evaluation & Documentation

- Background research and evaluation of external food data sources.
- Food storage reference research and data coverage analysis.
- Identification and documentation of ingredient-matching inconsistencies.
- Notebook evaluation, testing, and research validation.
- Technical documentation and project recommendations.
- Collaborative maintenance of group documentation and the project journal.
- Live application testing and feedback.

### Chrishandra Lewich | Food Recall Research, Notebook Development, Testing & Documentation

- FDA and USDA food recall research.
- Evaluation of food recall data sources and retrieval methods.
- Primary development of the original FDA and USDA food recall notebooks.
- Development and execution of initial food recall tests.
- Documentation of recall data retrieval, testing procedures, and observed results.
- Recall-related research and functional validation support.
- Collaborative live application testing and feedback.
- Collaborative maintenance of group documentation and the project journal.

Chrishandra led the original development of the food recall notebooks, establishing the foundation for SmartPantry's recall functionality.

### Mahdi Mohammad Khani | Food Storage & Expiration Guidance

- Food storage and expiration research.
- Initial USDA FoodKeeper integration contributions.
- Evaluation of food storage reference materials.
- Contributions to ingredient-specific storage recommendations and expiration guidance.
- Live application testing and feedback.

### Courtney | Initial Barcode & Product Data Exploration

- Initial exploration of barcode scanning usage.
- Conceptual contributions regarding the use of Open Food Facts as a product information source.

### Technical Leadership & Collaborative Validation

The final application architecture, functional implementation, system integration, technical refinements, and comprehensive automated testing were led by **Samira Gevara**, with collaborative live application testing, functional validation, and feedback provided by **Chrishandra, Hnin, and Mahdi**.

Their contributions supported the identification of usability issues, evaluation of application functionality, and continued refinement of SmartPantry AI throughout its development.

Individual research, development, testing, documentation, and conceptual contributions are acknowledged above to accurately represent each team member's involvement in the project.

---

## 🛠️ Technology Stack

### Application Development & Infrastructure

| Technology | Purpose |
|---|---|
| Python | Core application development, backend logic, and data processing |
| Streamlit | Interactive web application and user interface |
| CSS | Custom application styling and visual refinement |
| [DynaPuff](https://fonts.google.com/specimen/DynaPuff) | Decorative headings and brand typography |
| [Nunito](https://fonts.google.com/specimen/Nunito) | Readable body text and interface typography |
| Google Fonts | Open-source font delivery and typography integration |
| Supabase | Cloud infrastructure, user authentication, and persistent pantry management |
| PostgreSQL | Relational database storage |
| SQLite | Earlier local database implementation retained for development and testing |

### Artificial Intelligence & Computer Vision

| Technology | Purpose |
|---|---|
| OpenAI API | AI-powered food image recognition and Mochi conversational assistance |
| OpenAI pretrained vision-capable model | Food identification from uploaded images |
| Natural Language Processing (NLP) | Conversational pantry commands and structured information extraction |
| OpenCV | Barcode image processing and computer vision operations |

### External APIs & Reference Data

| Technology / Source | Purpose |
|---|---|
| Open Food Facts | Barcode-based product information |
| USDA FoodData Central | Evaluated supplementary product data source (research only; integration deferred) |
| Spoonacular API | Recipe discovery and detailed recipe information |
| USDA FoodKeeper | Food storage recommendations and reference data |
| FoodSafety.gov | Food storage and safety reference information |
| Oregon State University Extension | Supplementary food storage guidance |
| FDA | Food recall information |
| USDA | Food recall information |

### Development, Testing & Version Control

| Technology | Purpose |
|---|---|
| Pytest | Automated unit, integration, and regression testing |
| unittest.mock | Simulated external service responses and controlled testing |
| Jupyter Notebook | Development experiments, evaluation, and reproducible testing |
| Google Colab | Cloud-based notebook execution and validation |
| Visual Studio Code | Primary development environment |
| Git | Version control |
| GitHub | Repository management, collaboration, and project documentation |
| GitHub Desktop | Branch management, commits, and synchronization |
| Streamlit Community Cloud | Web application deployment |

### Application Architecture

SmartPantry AI follows a modular architecture that separates the user interface, application logic, external service integrations, reference datasets, database operations, and automated testing.

This separation supports maintainability, independent module testing, and continued feature development.

---

## 🔐 API Keys & Security

SmartPantry AI uses environment variables to manage external service credentials securely.

### Environment Variables

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | AI image recognition and Mochi conversational assistance |
| `SPOONACULAR_API_KEY` | Recipe discovery and detailed recipe retrieval |
| `SUPABASE_URL` | Supabase project connection |
| `SUPABASE_KEY` | Supabase publishable or anonymous client key |

Open Food Facts does not require an API key for the current product lookup implementation.

### Security Practices

- Never commit actual API keys or credentials to GitHub.
- Store local credentials in a `.env` file.
- Use `.env.example` as the configuration template.
- Keep `.env` excluded from version control through `.gitignore`.
- Use deployment secrets for hosted application environments.
- Use a Supabase publishable or anonymous client key, never a privileged service-role key in the application.
- Maintain appropriate Row Level Security policies to protect user-associated pantry records.
- Use mocked external service responses during automated testing whenever possible.

---

## ▶️ Running SmartPantry Locally

### Prerequisites

- Python installed.
- Git installed.
- Internet connectivity for live external service integrations.
- Valid API credentials for enabled live features.
- A configured Supabase project for authenticated pantry functionality.

Python 3.12.10 is the primary development environment. The latest automated regression suite has also been successfully executed using Python 3.14.3.

### 1. Clone the Repository

```bash
git clone https://github.com/SmartPantry-AI/smartpantry-ai.git
cd smartpantry-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```bash
python -m pip check
```

### 5. Configure Environment Variables

Create a local `.env` file using the provided `.env.example` template.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Windows Command Prompt:**

```cmd
copy .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Replace the placeholders with valid credentials:

```env
OPENAI_API_KEY=your_openai_api_key_here
SPOONACULAR_API_KEY=your_spoonacular_api_key_here
SUPABASE_URL=your_supabase_project_url_here
SUPABASE_KEY=your_supabase_publishable_or_anon_key_here
```

Never upload the completed `.env` file to GitHub.

### 6. Configure Database Access

Authenticated pantry functionality requires a Supabase project configured with the appropriate database schema, authentication settings, and Row Level Security policies.

API credentials alone do not automatically create the required database structure.

For database configuration and authentication setup instructions, refer to the [Supabase Setup Guide](docs/supabase_setup.md).

### 7. Launch SmartPantry

From the repository root, run:

```bash
python -m streamlit run app/app.py
```

Streamlit will provide a local application URL, typically:

```text
http://localhost:8501
```

Open the URL in a web browser to access SmartPantry AI.

---

## 🧪 Running Automated Tests

SmartPantry includes an automated test suite covering application logic, external service integrations, input validation, and regression testing.

### Standard Test Execution

From the repository root, run:

```bash
python -m pytest -q
```

For detailed test output:

```bash
python -m pytest -v
```

### Testing Without Live API Credentials

Mocked tests allow developers to evaluate supported application functionality without making unnecessary live API requests.

Some tests require an OpenAI environment variable to satisfy configuration checks, even when external API responses are mocked.

In a test environment without real credentials, use a temporary placeholder.

**Windows PowerShell:**

```powershell
$env:OPENAI_API_KEY = "test-key"
python -m pytest -q
Remove-Item Env:OPENAI_API_KEY
```

**Windows Command Prompt:**

```cmd
set OPENAI_API_KEY=test-key
python -m pytest -q
set OPENAI_API_KEY=
```

**macOS / Linux:**

```bash
OPENAI_API_KEY=test-key python -m pytest -q
```

The placeholder is intended exclusively for mocked automated testing. It cannot authenticate live OpenAI requests.

Use these commands in a dedicated test terminal without existing live credentials.

### Latest Verified Test Results

```text
471 passed, 3 subtests passed
```

Automated testing should be completed before merging feature branches or conducting additional live API validation.

Live application testing is performed separately using valid credentials and controlled test scenarios.

---

## 📁 Repository Structure

SmartPantry AI follows a modular repository structure that separates application interfaces, backend functionality, reference data, database configuration, research, documentation, and automated testing.

```text
smartpantry-ai/
│
├── .streamlit/
│
├── app/
│   ├── components/
│   │   ├── invitation_bridge.py
│   │   └── theme.py
│   └── app.py
│
├── assets/
├── data/
│
├── docs/
│   ├── images/
│   ├── github-workflow.md
│   ├── supabase_setup.md
│   └── usability_test_report_phase4.md
│
├── modules/
│   ├── __init__.py
│   ├── ai_assistant.py
│   ├── barcode_lookup.py
│   ├── image_recognition.py
│   ├── pantry_database.py
│   ├── pantry_grouping.py
│   ├── pantry_manager.py
│   ├── recall_checker.py
│   ├── recipe_recommender.py
│   ├── storage_guidance.py
│   ├── supabase_auth.py
│   ├── supabase_client.py
│   └── supabase_pantry.py
│
├── notebooks/
│   ├── README.md
│   ├── ai_assistant.ipynb
│   ├── barcode_lookup.ipynb
│   ├── image_recognition.ipynb
│   ├── recall_checker.ipynb
│   ├── recipe_recommender.ipynb
│   ├── shelf_life_data_sourcing.ipynb
│   ├── smartpantry_integration.ipynb
│   └── storage_guidance.ipynb
│
├── supabase/
├── test_images/
│
├── tests/
│   ├── data/
│   ├── results/
│   ├── README_tests.md
│   ├── test_ai_assistant.py
│   ├── test_barcode_lookup.py
│   ├── test_image_recognition.py
│   ├── test_mochi_app_integration.py
│   ├── test_pantry_database.py
│   ├── test_pantry_grouping.py
│   ├── test_pantry_manager.py
│   ├── test_recall_app_integration.py
│   ├── test_recall_checker.py
│   ├── test_recipe_integration.py
│   ├── test_recipe_recommender.py
│   ├── test_storage.py
│   ├── test_supabase_auth.py
│   ├── test_supabase_client.py
│   └── test_supabase_pantry.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

### Directory Responsibilities

| Directory | Purpose |
|---|---|
| `.streamlit/` | Streamlit application configuration |
| `app/` | Main application interface and navigation |
| `app/components/` | Shared application components and visual theming |
| `assets/` | Application visual assets |
| `data/` | Reference datasets and supporting data |
| `docs/` | Technical documentation, setup guides, and usability evaluation |
| `modules/` | Core application logic and external service integrations |
| `notebooks/` | Research, development experiments, and reproducible evaluations |
| `supabase/` | Supabase-related project resources |
| `test_images/` | Images used during application development and evaluation |
| `tests/` | Automated tests and integration validation |
| `tests/data/` | Supporting test data |
| `tests/results/` | Documented test results, evaluations, and technical findings |

---

## 📓 Research & Development Notebooks

SmartPantry AI includes Jupyter notebooks documenting research, individual feature development, experimental validation, and integrated application testing.

### Master Integration Notebook

**[SmartPantry AI Master Integration Notebook](notebooks/smartpantry_integration.ipynb)**

The master notebook provides a centralized resource for reviewing integrated SmartPantry functionality and executing documented validation workflows.

It is intended to support academic evaluation, technical demonstrations, and reproducible project testing.

Mocked testing workflows reduce reliance on live external services and unnecessary API costs.

### Individual Development Notebooks

| Notebook | Purpose |
|---|---|
| [AI Assistant](notebooks/ai_assistant.ipynb) | Mochi conversational assistance and pantry command validation |
| [Barcode Lookup](notebooks/barcode_lookup.ipynb) | Barcode identification and product information retrieval |
| [Image Recognition](notebooks/image_recognition.ipynb) | AI-powered food identification and evaluation |
| [Recall Checker](notebooks/recall_checker.ipynb) | Food recall data retrieval, research, and screening development |
| [Recipe Recommender](notebooks/recipe_recommender.ipynb) | Recipe discovery, ingredient matching, and recommendation development |
| [Shelf Life Data Sourcing](notebooks/shelf_life_data_sourcing.ipynb) | Food storage reference research and dataset evaluation |
| [Storage Guidance](notebooks/storage_guidance.ipynb) | Source-based storage recommendations and validation |

Additional notebook information is available in the [Notebook Documentation](notebooks/README.md).

---

## 📖 Supporting Documentation & Evaluation

### Technical Documentation

- [GitHub Development Workflow](docs/github-workflow.md)
- [Supabase Setup Guide](docs/supabase_setup.md)
- [Phase 4 Usability Test Report](docs/usability_test_report_phase4.md)
- [Automated Testing Documentation](tests/README_tests.md)

### Documented Research & Test Results

The [Test Results Directory](tests/results/) contains documented evaluations, technical findings, and validation results covering:

- Barcode identification and product lookup.
- Supplementary barcode data source evaluation.
- AI-powered food image recognition.
- Mochi conversational assistance.
- Pantry recommendation eligibility.
- Product metadata integration.
- Recall screening and metadata integration.
- Recipe recommendation and recall-related safeguards.
- Source-based storage guidance.
- Streamlit application functionality.
- Supabase security and database integration.

### Featured Evaluation Documents

- [Barcode Source Evaluation](tests/results/barcode_source_evaluation.md)
- [Barcode Lookup Test Results](tests/results/barcode_lookup_test_results.md)
- [Image Recognition Test Results](tests/results/image_recognition_test_results.md)
- [Mochi AI Test Results](tests/results/mochi_test_results.md)
- [Streamlit Application Test Results](tests/results/streamlit_app_test_results.md)

These resources preserve the development process, research findings, observed results, implementation decisions, and known limitations of SmartPantry AI.


## Licensing and Third-Party Attribution

SmartPantry AI incorporates external datasets, APIs, software libraries, and visual resources governed by their respective licenses and service agreements.

Detailed source attribution, identified licensing conditions, implementation considerations, and outstanding review requirements are documented in:

- [Third-Party Notices and Attribution](THIRD_PARTY_NOTICES.md)

Public repository access does not constitute a general open-source license for original SmartPantry AI project materials.

Additional licensing, intellectual property, privacy, and commercial deployment reviews are planned before commercial release.

---

## 📚 Capstone Project

SmartPantry AI is a collaborative academic capstone project.

The repository serves as the team's shared environment for application development, integration, testing, documentation, and project evaluation.

The current prototype demonstrates how AI-powered image recognition, natural-language assistance, external food data sources, and persistent cloud storage can be combined into a household food management application.

Development continues with a focus on improving reliability, usability, and coverage of the existing features.

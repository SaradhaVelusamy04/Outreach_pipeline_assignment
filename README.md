# Automated Outreach Pipeline

An automated, modular Python command-line utility for B2B sales development and prospecting outreach. 

The pipeline works by accepting a target seed company domain (e.g. `stripe.com`), identifying lookalike/similar companies via Apollo, finding relevant decision-makers at those companies via Prospeo, validating and retrieving their direct email addresses via Eazyreach, and executing personalized cold email sequences via Brevo (formerly Sendinblue) upon user confirmation.

## Features

- **Domain-Based Lookalike Finder**: Programmatic company matching using Apollo.io.
- **Decision-Maker Discovery**: Job title and seniority based querying using Prospeo.
- **Contact & Email Enrichment**: Direct contact discovery including LinkedIn profiles and verified email addresses via Prospeo.
- **Personalized Cold Outreach**: Transactional HTML template generation and email delivery via Brevo.
- **Interactive User Control**: Display compiled targets in a clean terminal table and choose between sending outreach to all, selecting specific contacts, or canceling.
- **Detailed Logging**: Comprehensive log tracing of API requests, payloads, status codes, response data, and client errors written to `outreach_pipeline.log`.
- **Intelligent Mock Mode**: Fully executable simulation fallback out-of-the-box (no API keys required for evaluation).

---

## Architecture

The project follows a clean, modular structure where each third-party API is encapsulated in its own client module:

```
e:/outreach-pipeline/
│
├── main.py            # Orchestration engine & Interactive Command Line interface
├── config.py          # Configuration manager, logging setup, and environment parser
├── apollo.py          # Apollo.io API integration (Similar Companies)
├── prospeo.py         # Prospeo.io API integration (Decision Makers, LinkedIn & Email)
├── eazyreach.py       # [DEPRECATED] Eazyreach integration — retained for compatibility only
├── brevo.py           # Brevo API integration (Email Transmission)
├── requirements.txt   # Third-party dependency definitions
├── README.md          # Project instructions and documentation
├── .env.example       # Example environment variables template
└── .env               # Active environment keys (gitignored)
```

---

## Installation & Setup

### Prerequisites
- Python 3.12 or higher
- Pip package manager

### 1. Clone or copy files to your directory
Ensure the file tree is organized as shown in the architecture list.

### 2. Install dependencies
Run pip from the root of the project:
```bash
pip install -r requirements.txt
```

### 3. Setup configuration
Copy the sample environment file to `.env`:
```powershell
copy .env.example .env
```
*(Or use `cp .env.example .env` on Unix shells).*

### 4. Running the application
By default, the `.env` file specifies `MOCK_MODE=True`. This allows you to run the complete pipeline without setting up actual API keys. It generates lookalikes, pulls mock executive contacts, designs emails, and previews them on the CLI.

To start the script:
```bash
python main.py
```

### 5. Running in Live Mode
To run with real data, edit `.env`, change `MOCK_MODE=False`, and fill in the corresponding API keys from your accounts:
```ini
MOCK_MODE=False
APOLLO_API_KEY=your_apollo_api_key
PROSPEO_API_KEY=your_prospeo_api_key
BREVO_API_KEY=your_brevo_api_key
BREVO_SENDER_EMAIL=outreach@yourcompany.com
BREVO_SENDER_NAME="Your Outreach Sender Name"
```

---

## Logging & Auditing

The system logs all API activities, failures, and responses to the file:
`outreach_pipeline.log`

Log format includes:
`[TIMESTAMP] [LOG_LEVEL] [MODULE] MESSAGE`

**Example Log Entries:**
- `2026-06-06 20:49:12,123 [INFO] [OutreachPipeline.Apollo] Finding companies similar to domain: stripe.com`
- `2026-06-06 20:49:13,456 [INFO] [OutreachPipeline.Brevo] Email sent successfully. Brevo Message ID: <202606061519.123456789@smtp-relay.brevo.com>`
- `2026-06-06 20:49:15,789 [ERROR] [OutreachPipeline.Prospeo] Prospeo API error: 401 - {"message": "Invalid API Key"}`

To trace or audit any run, open or tail `outreach_pipeline.log`.


The workflow of this project is:

```
Apollo → Prospeo → Brevo
```

Prospeo handles contact discovery, LinkedIn profile retrieval, and email retrieval in a single step.

---

## Latest Vocallabs Update

As per Vocallabs clarification, **Prospeo** is now used for:

- **Contact discovery** — Finding decision-makers at target companies
- **LinkedIn profile retrieval** — Direct LinkedIn URL returned per contact
- **Email retrieval** — Verified email address returned per contact

Each contact returned by Prospeo follows this structure:

```json
{
  "name": "John Doe",
  "title": "VP Sales",
  "linkedin": "https://linkedin.com/in/johndoe",
  "email": "john@company.com"
}
```

**Eazyreach integration has been deprecated** and is no longer part of the active workflow. The `eazyreach.py` module is retained for compatibility only and is not imported by any active pipeline code.

**Active pipeline flow:**
```
Apollo → Prospeo → Brevo
```
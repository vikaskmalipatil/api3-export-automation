# API 3 EXPORT Automation System (EmailPro)

## What API 3 EXPORT is
The API 3 EXPORT Automation System (built on top of the EmailPro framework) is a comprehensive pipeline for a Singing Bowls export business. It automates the process of finding potential buyers online, extracting and validating their contact information, classifying them using AI, and conducting personalized outreach via Gmail with company presentations attached.

## Architecture
The project follows a modular structure to separate concerns:
- **`search/`**: Adapters for discovering buyers across various platforms (Google, Directories, Websites). Includes mock/demo adapters for restricted platforms like LinkedIn/Facebook.
- **`extraction/`**: Logic for parsing emails and normalized buyer data from search results.
- **`validation/`**: Syntax and pattern-based email validation to ensure deliverability.
- **`outreach/`**: Gmail SMTP integration, personalization, and attachment handling.
- **`reports/`**: Campaign performance tracking and CSV export.
- **`data/`**: Centralized CSV storage for buyers (`buyers.csv`), categorized lists, and outreach history (`sent_log.csv`).

## Installation
1. Clone the repository.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Environment Variables
Create a `.env` file in the root directory based on `.env.example`:
```
GEMINI_API_KEY=your_gemini_api_key
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_gmail_app_password
SENDER_EMAIL=your_email@gmail.com
```
*Note: Never commit your `.env` file.*

## Demo Mode
The system features a **Demo Mode** to safely test the entire pipeline without sending real emails or making live API calls to restricted platforms. 
- During **Buyer Discovery**, demo adapters simulate finding leads.
- During **Campaign Sending**, selecting "Demo Mode" simulates the SMTP process and updates the logs without actually dispatching emails.

## Gemini Configuration
To enable AI classification of business vs. individual emails, provide a valid `GEMINI_API_KEY`. If omitted, the system falls back to a Demo Classification mode using basic domain rules.

## Gmail Configuration
For live sending, you must use a **Gmail App Password**. Do not use your primary account password. Set `SMTP_USERNAME` to your Gmail address and `SMTP_PASSWORD` to the App Password.

## Buyer Discovery
Navigate to the **Buyers** tab to search for leads using keywords like "Singing Bowls" and "Importer". The system simulates extraction, validates emails, and automatically removes duplicates against your existing `buyers.csv` database.

## Classification
The **Classify** tab uses Google's Gemini API to categorize valid leads into `BUSINESS` and `INDIVIDUAL` segments, allowing for highly targeted campaigns.

## Campaign Sending
On the **Send** tab, you can compose personalized emails (using `{greeting}`). The system automatically attaches `assets/company_presentation.pdf`. It cross-references `sent_log.csv` to ensure previously contacted buyers are skipped.

## Reports
The **Reports** tab provides a complete visualization of your pipeline: total buyers found, validation rates, classification splits, and delivery success rates. You can download the full history as a CSV.

## Limitations
- This system uses mock adapters for platforms with strict anti-bot protections (e.g., LinkedIn, Facebook) to comply with terms of service.
- SQLite is bypassed in favor of CSV storage to meet the specific flat-file requirements of the API 3 specification.

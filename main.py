import sys
import os
import re
from config import MOCK_MODE, BREVO_SENDER_NAME, get_logger
import csv
import apollo
import prospeo
import brevo

logger = get_logger("Main")

# Terminal Color Codes
GREEN = "\033[92m"
BLUE = "\033[94m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"

def clear_console():
    os.system("cls" if os.name == "nt" else "clear")

def print_header():
    border = "=" * 65
    print(f"{BLUE}{BOLD}{border}")
    print("        AUTOMATED OUTREACH PIPELINE (Python 3.12)")
    print(f"        Mode: {'MOCK (SIMULATION)' if MOCK_MODE else 'LIVE (EXTERNAL APIS)'}")
    print(f"{border}{RESET}\n")

def validate_domain(domain: str) -> bool:
    """Simple regex to validate a domain structure."""
    pattern = r"^([a-z0-9]+(-[a-z0-9]+)*\.)+[a-z]{2,}$"
    return bool(re.match(pattern, domain.lower().strip()))

def run_pipeline():
    clear_console()
    print_header()

    # Step 1: Input seed company domain
    while True:
        domain_input = input(f"{BOLD}Enter a target company domain (e.g. stripe.com): {RESET}").strip()
        if not domain_input:
            print(f"{RED}Domain cannot be empty. Please try again.{RESET}")
            continue
        if not validate_domain(domain_input):
            print(f"{RED}Invalid domain format. Example formats: stripe.com, app.google.co.uk{RESET}")
            continue
        break

    seed_domain = domain_input.lower()
    logger.info(f"Pipeline started for seed domain: {seed_domain}")

    # Step 2: Use Apollo API to find similar companies
    print(f"\n{BLUE}[1/4] Querying Apollo API to find similar companies...{RESET}")
    try:
        similar_companies = apollo.get_similar_companies(seed_domain)
        if not similar_companies:
            print(f"{YELLOW}No similar companies found for domain '{seed_domain}'.{RESET}")
            logger.warning(f"No similar companies found for domain: {seed_domain}")
            return
        print(f"{GREEN}Found {len(similar_companies)} similar companies:{RESET}")
        for idx, comp in enumerate(similar_companies, 1):
            print(f"   {idx}. {BOLD}{comp['name']}{RESET} ({comp['domain']}) | Industry: {comp['industry']} | Employees: {comp['employees']}")
    except Exception as e:
        print(f"{RED}Error fetching similar companies: {str(e)}{RESET}")
        logger.error(f"Error in similar company stage: {str(e)}")
        return

    # Step 3: Use Prospeo API to find decision makers and retrieve emails
    print(f"\n{BLUE}[2/4] Finding decision makers and emails via Prospeo...{RESET}")
    leads = []
    lead_id = 1
    for comp in similar_companies:
        comp_domain = comp["domain"]
        comp_name = comp["name"]
        comp_industry = comp["industry"]
        print(f" -> Querying contacts at {BOLD}{comp_name}{RESET} ({comp_domain})...")
        try:
            contacts = prospeo.get_decision_makers(comp_domain)
            if not contacts:
                print(f"    {YELLOW}No contacts found.{RESET}")
                continue
            for contact in contacts:
                name = contact["name"]
                title = contact["title"]
                linkedin = contact.get("linkedin", "")
                email = contact["email"]
                print(f"    - Contact found: {name} ({title})")
                print(f"      Email found via Prospeo...")
                leads.append({
                    "id": lead_id,
                    "company_name": comp_name,
                    "company_domain": comp_domain,
                    "company_industry": comp_industry,
                    "name": name,
                    "title": title,
                    "linkedin": linkedin,
                    "email": email,
                })
                lead_id += 1
        except Exception as e:
            print(f"    {RED}Error processing company {comp_name}: {str(e)}{RESET}")
            logger.error(f"Error in contact/email stage for company {comp_name}: {str(e)}")

    if not leads:
        print(f"\n{YELLOW}No leads with contacts could be compiled. Pipeline stopped.{RESET}")
        logger.warning("No leads compiled in run.")
        return

    # Print Compiled Leads Table
    print(f"\n{GREEN}{BOLD}=== COMPILED TARGET LEADS ==={RESET}")
    print(f"{'ID':<4} | {'Company':<22} | {'Name':<22} | {'Title':<20} | {'Email':<30} | {'LinkedIn':<40}")
    print("-" * 145)
    for lead in leads:
        name_str = lead["name"]
        email_str = lead["email"] if lead["email"] else "N/A"
        linkedin_str = lead.get("linkedin") or "N/A"
        print(f"{lead['id']:<4} | {lead['company_name'][:22]:<22} | {name_str[:22]:<22} | {lead['title'][:20]:<20} | {email_str[:30]:<30} | {linkedin_str[:40]:<40}")
    print("-" * 145)

    # Export leads to CSV for record-keeping
    try:
        csv_file = "leads.csv"
        with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Company", "Name", "Title", "Email", "LinkedIn"])
            for lead in leads:
                writer.writerow([
                    lead["company_name"],
                    lead["name"],
                    lead["title"],
                    lead["email"] or "",
                    lead.get("linkedin") or ""
                ])
        print(f"{GREEN}Leads exported to {csv_file}{RESET}")
    except Exception as e:
        print(f"{RED}Failed to export CSV: {e}{RESET}")

    # Step 5: Ask for confirmation before sending emails
    print(f"\n{BLUE}[3/4] Confirmation Before Outreach{RESET}")
    while True:
        print("Choose an option:")
        print("  [1] Send emails to ALL verified leads")
        print("  [2] Select specific leads by ID (comma separated, e.g. 1,3)")
        print("  [3] Cancel and exit")
        choice = input(f"{BOLD}Enter choice (1-3): {RESET}").strip()
        target_leads = []
        if choice == "1":
            target_leads = [l for l in leads if l["email"]]
            if not target_leads:
                print(f"{YELLOW}No leads have valid email addresses.{RESET}")
                break
            break
        elif choice == "2":
            ids_input = input(f"{BOLD}Enter Lead IDs to target (e.g. 1, 3): {RESET}").strip()
            try:
                selected_ids = [int(i.strip()) for i in ids_input.split(",") if i.strip()]
                target_leads = [l for l in leads if l["id"] in selected_ids and l["email"]]
                if not target_leads:
                    print(f"{YELLOW}No matching leads with email addresses found for specified IDs.{RESET}")
                    continue
                break
            except ValueError:
                print(f"{RED}Invalid ID format. Please use numbers separated by commas.{RESET}")
                continue
        elif choice == "3":
            print(f"\n{YELLOW}Outreach canceled by user. Exiting.{RESET}")
            logger.info("Pipeline outreach run canceled by user.")
            sys.exit(0)
        else:
            print(f"{RED}Invalid choice. Please select 1, 2, or 3.{RESET}")

    # Step 6: Use Brevo API to send emails
    print(f"\n{BLUE}[4/4] Sending outreach emails via Brevo API...{RESET}")
    success_count = 0
    for lead in target_leads:
        name = lead["name"]
        first_name = name.split()[0] if name else "there"
        to_email = lead["email"]
        to_name = name
        company_name = lead["company_name"]
        industry = lead["company_industry"]
        subject = f"Growth insights for {company_name}"
        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333333; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px;">
                <h2 style="color: #2b6cb0;">Hi {first_name},</h2>
                <p>I came across {company_name} while researching companies in the <strong>{industry}</strong> sector. I noticed that your team is focused on growth and innovation, and I thought it would be valuable to connect.</p>
                <p>We've developed an automated outreach workflow that helps organizations identify qualified prospects and streamline engagement processes. Would you be open to a brief conversation next week?</p>
                <p style="margin-top: 30px;">Best regards,<br><strong>{BREVO_SENDER_NAME}</strong></p>
            </body>
        </html>
        """
        print(f" -> Sending email to {BOLD}{to_name}{RESET} ({to_email})...")
        sent = brevo.send_email(to_email, to_name, subject, html_content)
        if sent:
            print(f"    {GREEN}Success!{RESET}")
            success_count += 1
        else:
            print(f"    {RED}Failed to send.{RESET}")

    print(f"\n{GREEN}{BOLD}Pipeline completed successfully!{RESET}")
    print(f"Successfully processed and sent {success_count}/{len(target_leads)} outreach emails.")
    logger.info(f"Pipeline execution finished. Sent {success_count}/{len(target_leads)} emails.")

if __name__ == "__main__":
    try:
        run_pipeline()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Process interrupted by user. Exiting.{RESET}")
        logger.info("Pipeline run terminated by KeyboardInterrupt.")
        sys.exit(0)
    except Exception as e:
        print(f"\n{RED}An unexpected error occurred: {str(e)}{RESET}")
        logger.critical(f"Unhandled exception in pipeline: {str(e)}", exc_info=True)
        sys.exit(1)

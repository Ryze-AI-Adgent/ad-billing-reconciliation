<!-- ryze-readme-header-v7 -->

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-ad-billing-reconciliation&amp;utm_content=readme_logo">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/ryze-wordmark-dark.png">
      <img alt="Ryze AI" src="assets/ryze-wordmark-light.png" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Ryze Ads Billing Reconciliation</h1>

<p align="center">Compare ad delivery costs, billed costs, and an invoice for the same billing period. The included sample CSV files show how to trace a difference back to specific campaign and invoice rows.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-ryze-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-ad-billing-reconciliation&amp;utm_content=readme_badge"><img alt="Ryze AI" src="https://img.shields.io/badge/Ryze_AI-FF6B35"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-and-ryze.gif" width="1280" height="640" alt="Ryze Ads Billing Reconciliation workflow comparison"></p>

| Capability | Without [Ryze](https://www.get-ryze.ai/) | With [Ryze](https://www.get-ryze.ai/) |
| --- | :---: | :---: |
| Check served cost, adjustments, and billed cost against each other using local CSVs | ✅ | ✅ |
| Compare billed totals with invoice documents | ✅ | ✅ |
| Flag duplicate invoice documents and differences in amounts | ✅ | ✅ |
| Read served cost for the billing period from a connected ad account | ❌ | ✅ |
| Break down served cost by campaign to investigate a difference in a connected account | ❌ | ✅ |
| Check whether delivery continued after the invoice cutoff using connected account data | ❌ | ✅ |

The tool reconciles spend, adjustments, and invoice data from local CSVs without Ryze. [Connect Ryze](https://help.get-ryze.ai/claude/connect) to save time pulling campaign spend alongside your reconciliation.

## Quick start

From the repository folder, run with Python 3.11 or later. No installation, account, or credentials are required.

~~~sh
python reconcile.py examples/served.csv examples/billed.csv examples/invoice.csv
~~~

~~~text
search USD served=100.00 adjustment=-5.00 billed=95.00 | examples/served.csv:2 | examples/billed.csv:2
video USD served=80.00 adjustment=-10.00 billed=70.00 | examples/served.csv:3 | examples/billed.csv:3
SYN-001 USD | examples/invoice.csv:2
campaigns=2 unique_documents=1 billed_total=165.00 invoice_total=165.00 difference=0.00
~~~

File paths use your operating system's separator. The difference is the invoice total minus the billed total. For each campaign, the CLI also checks that billed cost equals served cost plus the adjustment, including its sign.

## Input and errors

| Input | Exact header |
| --- | --- |
| Served | `campaign,currency,served` |
| Billed | `campaign,currency,adjustment,billed` |
| Invoice | `document_id,currency,total` |

Use one billing period, one currency, and one unique invoice ID. Include the same set of campaigns in both campaign files. Use a decimal point and two decimal places. Leave out currency symbols and thousands separators. Only adjustments can be negative.

Run the command again with `examples/invoice_mismatch.csv` as the last file. The tool exits with code 1 and reports `difference=3.00`. If you use `examples/invoice_duplicate.csv`, the tool flags both duplicate rows and counts one document for 165.00. It rejects conflicting rows with the same invoice ID. Exit code 0 means the totals balance, code 1 means a difference, and code 2 means invalid input or usage.

The tool checks the arithmetic in the files. It does not check whether dates align across files, taxes or currency conversions are correct, or an invoice is paid or due. The sample files contain no real account or financial records.

Google documents [served and billed cost](https://support.google.com/google-ads/answer/1704443) and [why the campaign and billing surfaces may differ](https://support.google.com/google-ads/answer/15934202). See [NOTICE](NOTICE) for source details.

## Tests

~~~sh
python -B -m unittest discover -s tests -v
~~~

## Related [Ryze](https://www.get-ryze.ai/) repositories

- [Ryze AI - Google Ads Claude Skills for Audits, Search Terms, Smart Bidding, Performance Max, and Budget Pacing](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-google-ads-skills): Google Ads Claude skills by [Ryze AI](https://www.get-ryze.ai/) for account audits, search terms, Smart Bidding, and Performance Max.
- [Ryze AI - Conversion Tracking Claude Skills for Google Ads, Meta Ads, and GA4](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-conversion-tracking-skills): Claude skills to audit conversion counts, reconcile order IDs and gate checkout tracking changes from exports.
- [Ryze AI - Google Ads + Meta Ads + GA4 - MCP Server](https://github.com/Ryze-AI-Adgent/ryze-google-ads-meta-ads-ga4-mcp-client-guides): Setup guides, example prompts, and a tool reference for using Google Ads, Meta Ads, and GA4 through the hosted [Ryze AI](https://www.get-ryze.ai/) MCP connector.

## License

[MIT](LICENSE)

See [NOTICE](NOTICE) for attribution.

---

<p align="center"><a href="https://www.get-ryze.ai/">Ryze AI</a> · <a href="https://help.get-ryze.ai/">Help Center</a></p>

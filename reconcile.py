"""Compare synthetic served, billed, and invoice CSVs for one billing period."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path
import re
import sys


def rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"INVALID_HEADER {path}: expected {','.join(fields)}")
        for row in reader:
            source = f"{path}:{reader.line_num}"
            if None in row or any(not value or value != value.strip() for value in row.values()):
                raise ValueError(f"INVALID_ROW {source}")
            if not re.fullmatch(r"[A-Z]{3}", row["currency"]):
                raise ValueError(f"INVALID_CURRENCY {source}")
            yield source, row


def amount(value, source, field, signed=False):
    if not re.fullmatch(r"-?[0-9]{1,14}(?:\.[0-9]{1,2})?", value):
        raise ValueError(f"INVALID_AMOUNT {source} column={field}")
    number = Decimal(value)
    if number < 0 and not signed:
        raise ValueError(f"INVALID_AMOUNT {source} column={field}")
    return number


def campaign_rows(path, fields):
    indexed = {}
    for source, row in rows(path, ("campaign", "currency", *fields)):
        key = (row["campaign"], row["currency"])
        if key in indexed:
            raise ValueError(f"DUPLICATE_CAMPAIGN {source} campaign={key[0]}")
        values = tuple(amount(row[field], source, field, field == "adjustment") for field in fields)
        indexed[key] = (source, *values)
    return indexed


def reconcile(served_path, billed_path, invoice_path):
    served = campaign_rows(served_path, ("served",))
    billed = campaign_rows(billed_path, ("adjustment", "billed"))
    if not served or served.keys() != billed.keys():
        raise ValueError(f"CAMPAIGN_SCOPE_MISMATCH served_only={sorted(served.keys() - billed.keys())} "
                         f"billed_only={sorted(billed.keys() - served.keys())}")

    documents = {}
    for source, row in rows(invoice_path, ("document_id", "currency", "total")):
        document_id = row["document_id"]
        entry = (row["currency"], amount(row["total"], source, "total"))
        if document_id in documents:
            first_source, first_entry = documents[document_id]
            if entry != first_entry:
                raise ValueError(f"CONFLICTING_DOCUMENT {document_id} {first_source} {source}")
            print(f"DUPLICATE_DOCUMENT {document_id} {source} matches {first_source}", file=sys.stderr)
        else:
            documents[document_id] = (source, entry)

    if len(documents) != 1:
        raise ValueError("INVOICE_SCOPE expected exactly one unique document per run")
    document_id, (invoice_source, (currency, invoice_total)) = next(iter(documents.items()))
    if {key[1] for key in served} != {currency}:
        raise ValueError("CURRENCY_SCOPE expected one matching currency across all three files")

    billed_total = Decimal(0)
    inconsistent = False
    for key in sorted(served):
        served_source, served_amount = served[key]
        billed_source, adjustment, billed_amount = billed[key]
        print(f"{key[0]} {currency} served={served_amount:.2f} adjustment={adjustment:.2f} "
              f"billed={billed_amount:.2f} | {served_source} | {billed_source}")
        if served_amount + adjustment != billed_amount:
            print(f"BILLED_ROW_MISMATCH {key[0]} {billed_source}", file=sys.stderr)
            inconsistent = True
        billed_total += billed_amount

    difference = invoice_total - billed_total
    print(f"{document_id} {currency} | {invoice_source}")
    print(f"campaigns={len(served)} unique_documents=1 billed_total={billed_total:.2f} "
          f"invoice_total={invoice_total:.2f} difference={difference:.2f}")
    return int(inconsistent or difference != 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="1.0.0")
    for field in ("served", "billed", "invoice"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    try:
        return reconcile(args.served, args.billed, args.invoice)
    except (OSError, ValueError, csv.Error) as error:
        print(f"INPUT_ERROR {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

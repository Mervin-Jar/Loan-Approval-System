#!/bin/bash
# Loan Approval System - Three Use Case Verification
# Expected: Case 1 -> Approved | Case 2 -> Rejected | Case 3 -> Requires Manual Review

BASE_URL="http://127.0.0.1:8000"

echo "========================================"
echo " CASE 1: Good credit — expecting APPROVED"
echo "========================================"
curl -s -X POST "$BASE_URL/loan/apply" \
  -H "Content-Type: application/json" \
  -d '{
    "application": {
      "applicant_id": "APP-000001",
      "age": 35,
      "annual_income": 120000,
      "employment_type": "salaried",
      "credit_score": 800,
      "loan_amount": 200000,
      "loan_tenure_months": 180,
      "existing_liabilities": 300,
      "location": "New York"
    }
  }' | python3 -m json.tool --no-ensure-ascii 2>/dev/null | grep -E '"classification"|"overall_risk_score"|"confidence_level"|"case_id"'

echo ""
echo "========================================"
echo " CASE 2: Bad credit — expecting REJECTED"
echo "========================================"
curl -s -X POST "$BASE_URL/loan/apply" \
  -H "Content-Type: application/json" \
  -d '{
    "application": {
      "applicant_id": "APP-000002",
      "age": 30,
      "annual_income": 25000,
      "employment_type": "unemployed",
      "credit_score": 450,
      "loan_amount": 250000,
      "loan_tenure_months": 60,
      "existing_liabilities": 1500,
      "location": "Chicago"
    }
  }' | python3 -m json.tool --no-ensure-ascii 2>/dev/null | grep -E '"classification"|"overall_risk_score"|"confidence_level"|"case_id"'

echo ""
echo "========================================"
echo " CASE 3: Good credit — expecting MANUAL REVIEW"
echo "========================================"
curl -s -X POST "$BASE_URL/loan/apply" \
  -H "Content-Type: application/json" \
  -d '{
    "application": {
      "applicant_id": "APP-000003",
      "age": 42,
      "annual_income": 65000,
      "employment_type": "self_employed",
      "credit_score": 720,
      "loan_amount": 420000,
      "loan_tenure_months": 240,
      "existing_liabilities": 800,
      "location": "Austin"
    }
  }' | python3 -m json.tool --no-ensure-ascii 2>/dev/null | grep -E '"classification"|"overall_risk_score"|"confidence_level"|"case_id"'

echo ""
echo "Done."

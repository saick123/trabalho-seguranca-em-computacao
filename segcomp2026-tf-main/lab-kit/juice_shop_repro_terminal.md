# OWASP Juice Shop - Registration Input Validation
# Terminal Reproduction Commands

## Summary
The /register endpoint accepts empty/null input fields and returns 200 OK with HTML content,
potentially bypassing server-side validation.

---

## Step 1: Test Empty Email & Password (JSON body)

curl -X POST "http://127.0.0.1:3000/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"","password":""}'

# Expected: 200 OK with HTML (VULNERABLE)
# Proper behavior would reject with 4xx error

---

## Step 2: Test Empty Fields with Form Data

curl -X POST "http://127.0.0.1:3000/register" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=&password="

# Expected: Check if validation bypassed

---

## Step 3: Test Whitespace Only Fields

curl -X POST "http://127.0.0.1:3000/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"   ","password":"   "}'

# Expected: May create user with whitespace credentials

---

## Step 4: Test Missing Password Only

curl -X POST "http://127.0.0.1:3000/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":""}'

# Expected: Should require minimum password validation

---

## Step 5: Verify Account Creation

curl -X POST "http://127.0.0.1:3000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"","password":""}' --verbose

# Try to login with empty credentials if account was created

---

## Impact Assessment
- **Severity:** Medium/High (depends on auth flow)
- **Impact:** Potential account creation without valid credentials
- **Risk:** Bypasses registration requirements, weak authentication

---

## Recommended Remediation
1. Server-side validation for email/password fields
2. Return 400 Bad Request for invalid input
3. Minimum password length and complexity checks
4. Email format validation with regex pattern matching
5. Implement proper error handling (no stack traces)

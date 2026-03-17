# Agent Workflow Integration Guide

Complete project delivery workflow showing how Manager, Senior Developer, and Testing Specialist agents collaborate to deliver quality software.

---

## Overview: The Three-Agent Delivery Model

```
PRODUCT OWNER/STAKEHOLDER
        |
        | (Requirements)
        v
    MANAGER ←→ SLACK/CHAT (Updates)
        |      GitHub Projects (Tracking)
        |
    +---+---+
    |       |
    v       v
DEVELOPER  TESTER
(Code)    (Quality)
    |       |
    +---+---+
        |
        v
    PRODUCTION (Quality Gate)
```

### Agent Roles

- **Manager**: Single point of contact with stakeholders; owns timeline and delivery
- **Senior Developer**: Owns code quality, architecture decisions, and unit testing
- **Testing Specialist**: Owns QA strategy, automation, and production quality gates

---

## Phase 1: Requirements & Planning

### 1.1 Manager Intake (Day 1)

**Manager** receives requirement from Product Owner:

> "We need a user registration feature with email verification"

**Manager Actions:**

```
1. Ask clarifying questions:
   - What's the timeline? (2 weeks? 4 weeks?)
   - User volume? (1K users/day? 100K users/day?)
   - Email provider expectations (SendGrid? AWS SES?)
   - Security requirements (2FA? Password complexity?)
   - Geo restrictions? GDPR compliance?

2. Create GitHub Projects Board:
   - Column: To Do | In Progress | In Review | Testing | Done
   - Add task cards for this feature

3. Post to Slack #project-updates:
   ✅ New feature intake: User Registration with Email Verification
   Timeline: Week 1-2 | Owner: @Developer
   Status: Requirements gathering in progress
```

**Example Requirements Document** (created by Manager):

```markdown
## Feature: User Registration with Email Verification

### Business Objective

Enable users to create accounts and verify ownership of email addresses.

### User Stories

- User Registration: User can enter email + password → account created, email sent
- Email Verification: User receives email → clicks link → account verified
- Resend Email: User can request new verification email if expired

### Acceptance Criteria

- Registration form validates email format and password strength
- Verification email arrives within 30 seconds
- Verification link valid for 24 hours
- User cannot login until email is verified
- All endpoints have rate limiting (10 reqs/min per IP)

### Non-Functional Requirements

- Performance: Registration endpoint < 500ms
- Security: Passwords hashed (bcrypt), verification tokens encrypted, HTTPS only
- Scalability: Support 1000 registrations/hour
- Reliability: 99.9% uptime, retry logic for email failures

### Out of Scope

- Social login (OAuth)
- Password reset (separate feature)
- Email templates (use standard HTML)

### Timeline

- Start: Week 1 Monday
- Dev: 3 days
- Testing: 2 days
- Deployment: Week 2 Friday
```

### 1.2 Manager Briefing with Developer (Day 1, EOD)

**Manager** contacts **Senior Developer**:

> "I have a new feature for you: User Registration with Email Verification. Review the requirements and let me know if you need clarification."

**Manager Posts** to Slack #project-updates:

```
📋 Feature assigned to @Developer
Requirement doc: [link to GitHub Projects]
Timeline: 3 days dev + 2 days testing = Week 2 Friday
```

**Developer Reviews** requirements and asks clarifications via Slack:

```
@Developer: A few questions on User Registration:
1. For email verification, should we generate JWT tokens or simple UUID strings?
2. What email provider? SendGrid or AWS SES or built-in SMTP?
3. Resend email—should we rate-limit to 1/hour?
4. Should we have captcha on registration form?

@Manager: Good questions:
1. Your choice—go with what makes sense architecturally
2. No preference; pick what fits our stack
3. Yes, 1 resend/hour per user
4. No, not for MVP

@Developer: Perfect. I'll design this today and have a plan by EOD.
```

---

## Phase 2: Design & Implementation

### 2.1 Developer Design (Day 1, EOD)

**Senior Developer** creates design and posts to Slack:

```
@Developer → @Manager:

📐 ARCHITECTURE DECISION: User Registration System

I've designed the registration flow with these architectural decisions:

1. **Email Verification Tokens**: UUID + expiration in database
   - Alternative: JWT with exp claim (less secure, need key rotation)
   - Decision: UUID for simplicity and revoke-ability

2. **Email Service**: AWS SES with async task queue (Celery)
   - Alternative: Built-in SMTP (slower, blocks request)
   - Decision: SES + Celery for 500ms response time target

3. **Password Hashing**: bcrypt with cost=12
   - Alternative: scrypt, Argon2 (overkill for MVP)
   - Decision: bcrypt well-tested, industry standard

4. **Rate Limiting**: Redis-backed (per IP + per email)
   - Registration: 5 per IP per hour
   - Resend email: 1 per user per hour

5. **Architecture Layers**:
```

FastAPI endpoint → Pydantic validation
↓
User service (business logic) → Password hashing, token generation
↓
Database (PostgreSQL) → Users table, verification_tokens table
↓
Celery task → Email sending (async)

```

**Effort Estimate:**
- Design & setup: 4 hours (DB schema, models, schemas)
- Core registration: 6 hours (endpoint, validation, hashing)
- Email verification: 5 hours (async task, token management)
- Unit tests: 8 hours (60+ test cases for all paths)
- Total: ~23 hours (can compress to 3 days with focus)

**Management Questions:**
❓ Any concerns with the SES + Celery approach?
❓ Should I plan for email template management now or hardcode for MVP?

@Manager: Looks solid. Email templates hardcoded for now. Ship SES + Celery.
```

**Manager Updates** GitHub Projects Board:

```
Card: "Design: Registration Architecture"
Status: ✅ DONE (Approved by Manager)

Card: "Implementation: User Registration Endpoint"
Status: 🚀 IN PROGRESS
Est. Hours: 6 | Owner: @Developer | Due: Day 3
```

**Manager Posts** to Slack #project-updates:

```
✅ Architecture designed & approved
Next: Development start (Day 2)
Timeline on track: Ship Week 2 Friday
```

### 2.2 Developer Implementation (Days 2-3)

**Senior Developer** codes with tests, commits frequently:

```bash
# Day 2: Morning - Database schema and models
git commit -m "feat: Add User and VerificationToken models"
# Tests: test_user_model_creation, test_token_expiration

# Day 2: Afternoon - Registration endpoint
git commit -m "feat: Add user registration endpoint with validation"
# Tests: test_registration_valid_email, test_registration_weak_password,
#        test_registration_duplicate_email, test_registration_rate_limit

# Day 3: Morning - Email verification flow
git commit -m "feat: Add email verification with Celery task"
# Tests: test_verification_token_generation, test_verification_success,
#        test_verification_expired_token, test_resend_email_limit

# Day 3: Afternoon - Final tests and coverage
git commit -m "test: Add edge case coverage for registration flow"
# Coverage: 92% (23 unit test cases, all passing locally)
```

**Developer Posts Daily Updates** to Slack:

**Day 2, EOD:**

```
@Manager - Daily Standup: User Registration Dev

✅ Done:
- Database schema (users, verification_tokens tables)
- User model with password hashing
- Registration endpoint with Pydantic validation
- 8 unit tests (email validation, password strength, duplicate check)

🚀 In Progress:
- Email verification flow with token expiration
- Async Celery task for sending emails

🚨 Blockers:
- Need AWS SES access keys—can you provide?

⏱️ ETA: Feature complete by end of Day 3 (tomorrow)
```

**Manager responds immediately** (Slack):

```
@Developer: SES credentials will be in your email in 5 mins.
No blockers on my end. Push hard!
```

**Day 3, EOD:**

```
@Manager - Daily Standup: User Registration Complete

✅ Done:
- Full registration + email verification flow
- 23 unit tests, 92% code coverage
- All tests passing locally
- PEP 8 compliant, type hints throughout
- Docstrings complete
- README updated with API examples

📊 Test Summary:
- Registration happy path: 3 tests ✅
- Validation errors: 5 tests ✅
- Rate limiting: 4 tests ✅
- Email verification: 7 tests ✅
- Edge cases: 4 tests ✅

🚀 Ready for QA Testing
- Local CI/CD pipeline passed
- Tests: pytest --cov shows 92% coverage
- No security issues (mypy clean, no injection risks)

Next: Handing off to @Tester for QA validation
```

**Manager Updates** GitHub Projects:

```
"Implementation: User Registration Endpoint" → ✅ DONE
"Implementation: Email Verification" → ✅ DONE

New Cards Created:
- "QA Testing: User Registration"
- "QA Testing: Email Verification"

Status: 🤝 HANDOFF TO TESTING SPECIALIST
```

---

## Phase 3: QA Testing & Quality Gates

### 3.1 Testing Specialist Intake (Day 4)

**Manager** hands off to **Testing Specialist**:

```
@Manager → @Tester (Slack):

"Registration feature is ready for QA testing.
Developer has 92% code coverage, 23 unit tests passing.
Review the README and setup test environment.
Questions before you start?"

@Tester: "Got it. Let me review the code and design test cases."
```

**Testing Specialist** reviews:

```
1. Code review (23 unit tests)
   ✅ Good coverage: happy path, edge cases, error handling
   ✅ Tests are independent and deterministic
   ✅ Excellent: Rate limiting, expiration, duplicate email handling

2. Test Plan Design (for QA automation)
   📝 Test cases to create:
   - Integration Tests: Full registration + email → verification flow
   - API Contract Tests: Registration endpoint responses
   - Security Tests: Password hashing validated, tokens encrypted
   - Performance Tests: Response time < 500ms under load
   - Rate Limit Tests: Verify limits enforced correctly
```

**Testing Specialist Posts** to Slack:

```
@Tester → @Manager:

🧪 QA TEST STRATEGY: User Registration Feature

Unit Tests Status:
✅ 23 tests from Developer (happy path + edge cases)
✅ 92% code coverage
✅ All passing

Test Automation Plan:
1. Integration Tests (8 tests): End-to-end flows
   - Register user + verify email + login
   - Rate limiting enforcement
   - Token expiration handling
   - Invalid token rejection

2. API Contract Tests (6 tests): Response validation
   - Registration response schema
   - Email verification response schema
   - Error responses (400, 429, 422)

3. Security Tests (5 tests): Vulnerability checks
   - No plaintext passwords in responses
   - Tokens not leaked in logs
   - SQL injection attempts blocked
   - XSS in email field blocked

4. Performance Tests (3 tests): Load testing
   - Registration < 500ms with 100 concurrent users
   - Email sending within SLA

5. Data Validation Tests (4 tests): Edge cases
   - 255-char email (max)
   - Unicode characters in password
   - Repeated resend requests
   - Token expiration boundary conditions

Total: 26 automated test cases (+ 23 unit tests = 49 total)
Coverage: 95%+ across all paths

Estimated execution time: 2 days
Timeline: Complete by end of Day 5 (Friday)

Ready to start building automation? Any concerns?
```

**Manager responds:**

```
@Manager → @Tester: Looks comprehensive. Build it out. Keep me posted daily.
Update GitHub Projects board as you progress.
```

### 3.2 Testing Specialist Implementation (Days 4-5)

**Testing Specialist** builds test automation:

```python
# integration_test_registration.py

@pytest.fixture
def user_data():
    return {"email": "test@example.com", "password": "SecurePass123!"}

def test_full_registration_flow(client, db):
    """Integration: Register → Verify → Login"""
    # 1. Register user
    response = client.post("/auth/register", json=user_data)
    assert response.status_code == 201
    user_id = response.json()["user_id"]

    # 2. User cannot login until verified
    login_response = client.post("/auth/login", json=user_data)
    assert login_response.status_code == 401  # Not verified

    # 3. Get verification token from DB (simulating email)
    token = db.query(VerificationToken).filter_by(user_id=user_id).first().token

    # 4. Verify email
    verify_response = client.post(f"/auth/verify/{token}")
    assert verify_response.status_code == 200

    # 5. Now login should work
    login_response = client.post("/auth/login", json=user_data)
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()

@pytest.mark.parametrize("invalid_email", ["notanemail", "test@", "@example.com"])
def test_registration_rejects_invalid_email(client, invalid_email):
    """Validation: Invalid email formats rejected"""
    response = client.post("/auth/register", json={"email": invalid_email, "password": "Pass123!"})
    assert response.status_code == 422

def test_rate_limiting_registration(client):
    """Rate Limit: Max 5 registrations per IP per hour"""
    for i in range(5):
        response = client.post("/auth/register", json={
            "email": f"user{i}@example.com",
            "password": "Pass123!"
        })
        assert response.status_code == 201

    # 6th attempt should be rate limited
    response = client.post("/auth/register", json={
        "email": "user6@example.com",
        "password": "Pass123!"
    })
    assert response.status_code == 429  # Too Many Requests

def test_security_no_plaintext_password_in_response(client):
    """Security: Response should never contain plaintext password"""
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "SecurePass123!"
    })
    response_json = response.json()
    assert "password" not in response_json
    assert "SecurePass123!" not in str(response_json)

def test_performance_registration_under_load(client):
    """Performance: Registration completes < 500ms under load"""
    import time
    from concurrent.futures import ThreadPoolExecutor

    def register_user(email):
        start = time.time()
        client.post("/auth/register", json={
            "email": email,
            "password": "Pass123!"
        })
        return time.time() - start

    with ThreadPoolExecutor(max_workers=100) as executor:
        times = list(executor.map(register_user, [f"user{i}@example.com" for i in range(100)]))

    avg_time = sum(times) / len(times)
    max_time = max(times)

    assert avg_time < 0.5, f"Avg time {avg_time}s exceeds 500ms target"
    assert max_time < 1.0, f"Max time {max_time}s exceeds 1s SLA"
```

**Testing Specialist Posts** Daily Updates to Slack:

**Day 4, EOD:**

```
@Tester → @Manager:

🧪 QA PROGRESS: User Registration Feature

✅ Completed:
- Integration Tests: 8 tests (all passing)
- API Contract Tests: 6 tests (all passing)
- Security Tests: 4 tests (1 issue found: See below)
- Performance Tests: 3 tests (all passing with good margins)

🚨 ISSUE FOUND - CRITICAL:
Issue: Plaintext password in server logs
- When registration fails, password gets logged for debugging
- This is a security vulnerability 🔴

Developer Action Required:
- Remove password from logs (sanitize sensitive data)
- Use structured logging instead of f-strings
- Re-run unit tests to verify fix

ETA for Fix: 2 hours (Developer owns this)
ETA for Re-test: 1 hour

Once fixed, I'll add explicit security tests to prevent regression.
```

**Manager reacts immediately:**

```
@Manager → @Developer:
Security issue in logs. See @Tester comment above.
Fix priority: HIGH
Do it now, let me know when done.

@Developer: I see it. Removing password from logs, using structured logging.
Committed fix 30 mins ago, re-running tests locally now.

pytest --cov ✅ All 23 tests passing
@Tester: Ready for re-test when you are.

@Tester: Re-testing now... ✅ Security issue resolved.
```

**Day 5, EOD:**

```
@Tester → @Manager:

🧪 QA TESTING COMPLETE ✅

Test Results:
- Unit Tests (Developer): 23 passing ✅
- Integration Tests: 8 passing ✅
- API Contract Tests: 6 passing ✅
- Security Tests: 5 passing ✅ (issue fixed)
- Performance Tests: 3 passing ✅
- Data Validation Tests: 4 passing ✅

Total: 49 test cases ✅
Code Coverage: 95% ✅
All scenarios validated ✅

Quality Gate Status: PASSED ✅
- No defects leaking to production
- All acceptance criteria met
- Performance targets exceeded
- Security hardened

Deployment Ready: YES ✅

Next: Ready for staging review + production deployment
```

### 3.3 Manager Sign-Off & Deployment (Week 2, Friday)

**Manager** collects sign-offs:

```
@Manager → @Stakeholder (Product Owner):

📦 FEATURE READY FOR DEPLOYMENT

Feature: User Registration with Email Verification
Timeline: On schedule ✅
Quality: All tests passing (49/49) ✅
Security: Reviewed & hardened ✅
Performance: Exceeds targets (avg 150ms, target 500ms) ✅

Developer: Completed 23 unit tests, 92% coverage
Tester: Completed 26 integration/automation tests

Approval to deploy to production?

@PO: APPROVED ✅

@Manager → Team (Slack):
🚀 READY TO DEPLOY
Feature: User Registration
Deployment Window: Friday 22:00 UTC
Owner: DevOps

All tests passing. All quality gates cleared.
Zero defects known. Ship it! 🎉
```

**GitHub Projects Board - Final State:**

```
✅ DONE (Completed this week):
- Requirements & Planning
- Design & Architecture
- Developer Implementation (23 unit tests)
- QA Testing & Automation (26 tests)
- Security Review
- Performance Validation
- Product Owner Approval

Status: 🚀 DEPLOYED TO PRODUCTION
```

---

## Communication Flow Diagram

```
WEEK 1
------
Mon: @Manager → Stakeholder (clarify requirements)
     @Manager → @Developer (brief on feature)
     @Developer designs, posts to Slack
     @Manager updates GitHub Projects

Tue: @Developer starts coding, daily standup Slack updates
     @Manager monitors progress

Wed: @Developer finishes, posts to Slack: "Ready for QA"
     @Manager → @Testing Specialist (handoff)

Thu: @Testing Specialist builds test automation
     Daily Slack updates
     ⚠️ Security issue found & fixed

Fri: @Testing Specialist: "All tests passing, ready to deploy"
     @Manager → @PO: "Approval to deploy?"
     @PO: "APPROVED ✅"
     🚀 DEPLOY TO PRODUCTION

POST-DEPLOYMENT
---------------
Mon: Monitor production, watch logs
     Team post-mortem if any issues
     Capture lessons learned
```

---

## Key Integration Points

### 1. **GitHub Projects Board**

```
"Shared source of truth for all stakeholders"

Columns: To Do | In Progress | In Review | Testing | Done

Workflow:
- Manager: Creates cards from requirements
- Developer: Updates status, adds effort estimates
- Tester: Adds test cards, tracks automation progress
- Manager: Moves cards to Done, reports completion
```

### 2. **Slack Communication**

```
"Real-time coordination and decision-making"

Channels:
- #project-updates: Manager posts status summaries
- #development: Developer posts code & architecture
- #testing: Tester posts test plans & results
- #blockers: Escalation channel for issues

Workflow:
- Daily standups via Slack messages (async)
- Real-time Q&A when clarification needed (inline)
- Manager makes binding decisions (always in writing)
```

### 3. **Code & Tests**

```
"Quality artifacts"

Developer Responsibilities:
- Code in Git with clear commit messages
- Unit tests with 80%+ coverage (pytest)
- Self-review before handoff
- Documentation (docstrings, README)

Testing Specialist Responsibilities:
- Integration tests (via pytest)
- Automation test suite (can be anywhere)
- Performance & security testing
- Final quality gate approval
```

### 4. **Handoff Protocol**

```
DEVELOPER → TESTER Handoff:
1. Developer posts: "Feature ready for QA"
2. Posts summary: Lines of code, test stats, coverage %, known issues
3. Posts README with "How to Test" section
4. Tester reviews code + unit tests
5. Tester posts: "Test plan created, starting automation"
6. Manager tracks in GitHub Projects: status = TESTING

TESTER → PRODUCTION Handoff:
1. Tester posts: "All tests passing, quality gates cleared"
2. Posts test results: Total tests, coverage %, defects
3. Posts known limitations (if any)
4. Manager → Stakeholder: "Ready for approval?"
5. Manager → Deployment: "Clear to deploy"
```

---

## Example: Multi-Feature Project Timeline

For a project with 3 features (Registration, Login, Forgot Password):

```
        Manager             Developer            Tester
         |                    |                    |
Week 1:  | Week 1           |                    |
    ╔═══╩════════╗           |                    |
    | Requirements|          |                    |
    ├──→ Developer brief     |                    |
    |     ↓                  |                    |
    |    ┌─────────────────┐ |                    |
    |    │ Design + Code   │ |                    |
    |    │ 23 Unit Tests   │ |                    |
    |    │ (3 days)        │ |                    |
    |    └─────────────────┘ |                    |
    |              ├─→ Handoff to Tester          |
    |               ↓         ╔═══════════════╗   |
    |               |         │ Integration   │   |
    |               |         │ + Security    │   |
    |               |         │ Testing       │   |
    |               |         │ (2 days)      │   |
    |               |         └───┬───────────┘   |
    |               |             ├──→ Sign-off   |
    ├──→ Approval   ←─────────────┘               |
    |     ↓         ↓        ↓                     |
    🚀 DEPLOY TO PRODUCTION                       |

PARALLEL EXECUTION:
- While Developer is on Feature 2, Tester finishes Feature 1 testing
- While Tester is on Feature 1, Manager is clarifying Feature 3 requirements
- Pipelined delivery: Every week 1 feature ships
```

---

## Quality Standards Summary

### Manager's Responsibility

- ✅ Requirements are clear and specific
- ✅ Timeline is realistic and communicated
- ✅ Stakeholders are informed and aligned
- ✅ Blockers are removed immediately
- ✅ Quality gates are enforced (no shipping without test coverage)
- ✅ Handoffs are clean and documented

### Developer's Responsibility

- ✅ Code follows best practices (SOLID, PEP 8, design patterns)
- ✅ Unit tests cover 80%+ of code
- ✅ All unit tests pass locally before commit
- ✅ Code is self-reviewed for quality
- ✅ CI/CD pipeline passes locally before push
- ✅ Documentation is complete (docstrings, README)

### Tester's Responsibility

- ✅ Test plan covers all acceptance criteria
- ✅ Integration tests and automation are comprehensive
- ✅ Security and performance are validated
- ✅ No defects leak to production
- ✅ Quality gates are the final check
- ✅ Test coverage reaches 95%+ combined with unit tests

---

## Tools Checklist

| Tool                | Owner     | Purpose                            |
| ------------------- | --------- | ---------------------------------- |
| **GitHub Projects** | Manager   | Task tracking, status board        |
| **Slack**           | All       | Communication, standups, decisions |
| **Git**             | Developer | Code version control               |
| **pytest**          | Developer | Unit testing framework             |
| **coverage.py**     | Developer | Code coverage measurement          |
| **pytest**          | Tester    | Integration/automation testing     |
| **Jira/GH Issues**  | Manager   | Detailed tracking (optional)       |

---

## Success Metrics

By following this workflow, you achieve:

- ✅ **Quality**: 95%+ test coverage, zero defects to production
- ✅ **Speed**: Features delivered on time (3 days dev + 2 days test = 1 week)
- ✅ **Clarity**: Everyone knows what's being done and why
- ✅ **Accountability**: Each role owns their piece; transparent progress
- ✅ **Coordination**: Agent handoffs are clean; no rework or miscommunication
- ✅ **Confidence**: Every deployment is backed by comprehensive testing

---

## Next Steps

**To use this workflow:**

1. Start a new project with `/Manager` "I have a new feature: [description]"
2. Manager clarifies → creates requirements → briefs Developer
3. Developer designs → codes → self-reviews → "Ready for QA"
4. Tester tests → automates → validates → "Quality gates cleared"
5. Manager → Stakeholder → Deploys

**Key principle**: Clear communication, clean handoffs, comprehensive testing.

Let your team know they can use this integration guide when starting new features or projects!

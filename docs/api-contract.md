# ClarityFlow API Contract

## `POST /analyze`

Analyzes an unstructured client request and returns a structured, evidence-backed project audit, confirmed-only brief, deliverables checklist, and prioritized clarification questions.

---

### Request

**Headers**
```http
Content-Type: application/json
```

**Body**
```json
{
  "text": "string (non-empty unstructured client request)"
}
```

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `text` | `string` | Yes | Raw, unstructured client request text. |

---

### Response (`200 OK`)

Matches `AnalyzeResponse` in [clarityflow.ts](file:///home/antigravity/Tharunkumar-76/ClarityFlow-TryHackingMe/frontend/src/types/clarityflow.ts).

#### Schema Overview

- `readiness_score` (`number`, `0–100`): Overall project readiness score.
- `readiness_status` (`"Ready" | "Needs Clarification" | "Not Ready"`): Readiness classification badge.
- `conflicts` (`ConflictItem[]`): Detected contradictions in the request.
  - `id` (`string`): e.g. `"CONF-01"`
  - `title` (`string`)
  - `description` (`string`)
  - `requirement_ids` (`string[]`)
  - `quotes` (`Array<{ text: string; start_offset: number | null; end_offset: number | null }>`)
- `requirements` (`RequirementItem[]`): Extracted requirements.
  - `id` (`string`): e.g. `"REQ-01"`
  - `title` (`string`)
  - `description` (`string`)
  - `status` (`"confirmed" | "unclear" | "missing"`)
  - `verbatim_quote` (`string | null`)
  - `start_offset` (`number | null`): 0-based inclusive character index in `text`.
  - `end_offset` (`number | null`): 0-based exclusive character index in `text`.
  - `was_downgraded` (`boolean`): `true` if auto-downgraded due to conflict or ambiguity.
  - `downgrade_reason` (`string`, optional)
- `brief` (`BriefSection[]`): Confirmed-only project brief sections.
  - `id` (`string`)
  - `label` (`string`)
  - `content` (`string`)
  - `is_tbc` (`boolean`, optional): `true` when marked `"To be confirmed"`.
- `checklist` (`ChecklistItem[]`): Interactive deliverables checklist.
  - `id` (`string`)
  - `requirement_id` (`string`)
  - `description` (`string`)
  - `completed` (`boolean`)
- `clarification_questions` (`ClarificationQuestion[]`): Priority-sorted questions.
  - `id` (`string`)
  - `priority` (`"P1" | "P2" | "P3"`)
  - `requirement_id` (`string`)
  - `question` (`string`)
  - `context` (`string`, optional)

---

### Sample Response (`200 OK`)

Matches `MOCK_CAFE_RESPONSE` in [mockCafeData.ts](file:///home/antigravity/Tharunkumar-76/ClarityFlow-TryHackingMe/frontend/src/data/mockCafeData.ts):

```json
{
  "readiness_score": 58,
  "readiness_status": "Needs Clarification",
  "conflicts": [
    {
      "id": "CONF-01",
      "title": "Contradictory Payment Requirement",
      "description": "The request asks for full Stripe & Apple Pay online checkout, but later states the store manager wants cash-only at the counter.",
      "requirement_ids": ["REQ-03", "REQ-04"],
      "quotes": [
        {
          "text": "full Stripe and Apple Pay integration at checkout so people can pay ahead",
          "start_offset": 351,
          "end_offset": 421
        },
        {
          "text": "keep it cash-only at the counter for now to avoid processing fees",
          "start_offset": 479,
          "end_offset": 544
        }
      ]
    }
  ],
  "requirements": [
    {
      "id": "REQ-01",
      "title": "Online Menu with Dietary Tags",
      "description": "Display espresso drinks, matcha, and pastries with clear pricing and vegan/gluten-free dietary tags.",
      "status": "confirmed",
      "verbatim_quote": "online menu where customers can browse espresso drinks, matcha, and pastries with clear pricing and dietary tags (vegan, gluten-free)",
      "start_offset": 103,
      "end_offset": 236,
      "was_downgraded": false
    },
    {
      "id": "REQ-02",
      "title": "Scheduled 15-Minute Pickup Slots",
      "description": "Allow customers to place pickup orders and select a 15-minute pickup time window.",
      "status": "confirmed",
      "verbatim_quote": "place pickup orders and choose a 15-minute pickup time slot",
      "start_offset": 267,
      "end_offset": 327,
      "was_downgraded": false
    },
    {
      "id": "REQ-03",
      "title": "Barista Order Readiness Admin View",
      "description": "Provide an admin/barista dashboard to view incoming orders and mark them as ready for pickup.",
      "status": "confirmed",
      "verbatim_quote": "an admin view for baristas to mark orders as ready",
      "start_offset": 798,
      "end_offset": 848,
      "was_downgraded": false
    },
    {
      "id": "REQ-04",
      "title": "Checkout Payment Method (Stripe/Apple Pay vs. Cash-Only)",
      "description": "Auto-downgraded from Confirmed because the client contradicted online Stripe/Apple Pay checkout with cash-only at the counter.",
      "status": "unclear",
      "verbatim_quote": "full Stripe and Apple Pay integration at checkout so people can pay ahead",
      "start_offset": 351,
      "end_offset": 421,
      "was_downgraded": true,
      "downgrade_reason": "Conflicting statement: \"cash-only at the counter for now\""
    },
    {
      "id": "REQ-05",
      "title": "Loyalty Points & Redemption Rules",
      "description": "Client wants a loyalty system (~1 point per dollar) but expiration policy and reward redemption rules are undecided.",
      "status": "unclear",
      "verbatim_quote": "some kind of loyalty points system, maybe 1 point per dollar, though we're not sure yet if points expire or how rewards are redeemed",
      "start_offset": 603,
      "end_offset": 737,
      "was_downgraded": false
    },
    {
      "id": "REQ-06",
      "title": "3-Week Launch Scope & Authentication",
      "description": "No mention of customer login/accounts (required for loyalty points), order notification channels (SMS/email), or menu CMS.",
      "status": "missing",
      "verbatim_quote": null,
      "start_offset": null,
      "end_offset": null,
      "was_downgraded": false
    }
  ],
  "brief": [
    {
      "id": "BRIEF-01",
      "label": "Project Overview",
      "content": "Build a mobile-first web application for Bean & Leaf Cafe enabling customers to browse the menu and schedule pickup orders.",
      "is_tbc": false
    },
    {
      "id": "BRIEF-02",
      "label": "Core Confirmed Scope",
      "content": "1. Interactive menu (espresso, matcha, pastries) with pricing and vegan/gluten-free tags.\n2. Pickup ordering with 15-minute time slot selection.\n3. Barista admin view to mark orders as ready.",
      "is_tbc": false
    },
    {
      "id": "BRIEF-03",
      "label": "Payment Processing",
      "content": "To be confirmed: Resolve Stripe/Apple Pay online checkout vs. cash-only at counter.",
      "is_tbc": true
    },
    {
      "id": "BRIEF-04",
      "label": "Loyalty Program",
      "content": "To be confirmed: Define point expiration, redemption tiers, and customer account requirements.",
      "is_tbc": true
    }
  ],
  "checklist": [
    {
      "id": "CHK-01",
      "requirement_id": "REQ-01",
      "description": "Menu catalog UI with category filters and vegan/gluten-free badges",
      "completed": false
    },
    {
      "id": "CHK-02",
      "requirement_id": "REQ-02",
      "description": "Pickup cart & 15-minute time slot selector",
      "completed": false
    },
    {
      "id": "CHK-03",
      "requirement_id": "REQ-03",
      "description": "Barista order queue view with \"Mark as Ready\" status toggle",
      "completed": false
    }
  ],
  "clarification_questions": [
    {
      "id": "Q-01",
      "priority": "P1",
      "requirement_id": "REQ-04",
      "question": "Should MVP checkout support online payments (Stripe/Apple Pay), cash-only at pickup, or both?",
      "context": "Blocks checkout architecture and payment gateway integration."
    },
    {
      "id": "Q-02",
      "priority": "P1",
      "requirement_id": "REQ-06",
      "question": "Do customers need accounts/login for MVP, and how should they be notified when an order is ready (SMS, email, or in-app)?",
      "context": "Required to scope authentication and notification services within the 3-week timeline."
    },
    {
      "id": "Q-03",
      "priority": "P2",
      "requirement_id": "REQ-05",
      "question": "For the loyalty program, do points expire, and what is the exact reward redemption threshold (e.g., 50 points = free drink)?",
      "context": "Needed before implementing loyalty ledger logic."
    },
    {
      "id": "Q-04",
      "priority": "P3",
      "requirement_id": "REQ-01",
      "question": "Will baristas/managers update menu items and prices via an admin CMS, or is a static menu acceptable for launch?",
      "context": "Helps confirm whether menu CRUD is needed for the 3-week launch."
    }
  ]
}
```

---

### Error Responses

#### `400 Bad Request` / `422 Unprocessable Entity`
Returned when `text` is missing, empty, or invalid.
```json
{
  "detail": "Input text must not be empty."
}
```

#### `500 Internal Server Error`
Returned when the analysis pipeline fails unexpectedly.
```json
{
  "detail": "Analysis failed due to an internal error."
}
```

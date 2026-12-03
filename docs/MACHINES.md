# Machine reference — 0.1.0a3

All six public machines are Alpha. No independent semantic or production verification is claimed. Inputs are caller-supplied. See the canonical [machine spec](../machines_open_core/spec.json).

## quote_integrity

For RAG developers and research agents: verify exact quotation containment against a supplied snapshot and independently expected SHA-256. A digest calculated from the same untrusted input is not evidence of authenticity. Reject fabricated or altered quotes; do not infer semantic entailment.

**Input example (synthetic):**

```json
{
  "text": "hello",
  "quote": "hello",
  "expected_sha256": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
}
```

**Input schema:**

```json
{
  "type": "object",
  "properties": {
    "text": {
      "type": "string",
      "maxLength": 1000000
    },
    "quote": {
      "type": "string",
      "maxLength": 10000
    },
    "expected_sha256": {
      "type": "string",
      "pattern": "^[a-f0-9]{64}$"
    }
  },
  "required": [
    "text",
    "quote",
    "expected_sha256"
  ],
  "additionalProperties": false
}
```

**Output contract:** {"type":"object","required":["actual_sha256","digest_matches","exact_quote_matches","normalized_quote_matches","local_integrity","limitations"]}

**Limitations:** No external source, authorship, freshness or semantic truth verification.

Run: `machines quote_integrity examples/quote.json` from a cloned repository. HTTP: `POST /api/run/quote_integrity` with body `{"inputs": <example object>}`. Remote MCP: invoke the tool named `quote_integrity` with the example object as arguments.

## outreach_signal_review

For B2B research teams: apply deterministic freshness, scope and counterevidence rules to already-labelled signals. This is not a lead finder, classifier of raw text, contact discovery service, or buyer verification system.

**Input example (synthetic):**

```json
{
  "as_of": "2026-12-03",
  "rows": [
    {
      "id": "synthetic-buyer",
      "relationship": "buyer",
      "signals": [
        {
          "id": "1",
          "kind": "buyer_request",
          "scope": "named_workflow",
          "source_ref": "synthetic:1",
          "observed_on": "2026-12-01",
          "status": "active"
        }
      ]
    }
  ]
}
```

**Input schema:**

```json
{
  "type": "object",
  "properties": {
    "rows": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {
            "type": "string"
          },
          "relationship": {
            "enum": [
              "buyer",
              "procurement",
              "prime",
              "referral_partner",
              "api_provider",
              "vendor",
              "investor",
              "professional",
              "unknown"
            ]
          },
          "signals": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "id": {
                  "type": "string"
                },
                "kind": {
                  "enum": [
                    "buyer_request",
                    "open_procurement",
                    "funded_work_package",
                    "explicit_subcontract_need",
                    "affected_transition",
                    "active_project",
                    "generic_partnership",
                    "general_capability",
                    "industry_deadline",
                    "historical_award",
                    "hiring",
                    "need_resolved",
                    "opt_out",
                    "no_external_vendors"
                  ]
                },
                "scope": {
                  "enum": [
                    "named_transaction",
                    "named_workflow",
                    "company_general",
                    "market"
                  ]
                },
                "source_ref": {
                  "type": "string"
                },
                "observed_on": {
                  "type": "string",
                  "format": "date"
                },
                "expires_on": {
                  "type": [
                    "string",
                    "null"
                  ],
                  "format": "date"
                },
                "status": {
                  "enum": [
                    "active",
                    "unknown",
                    "closed"
                  ]
                }
              },
              "required": [
                "id",
                "kind",
                "scope",
                "source_ref",
                "observed_on",
                "status"
              ],
              "additionalProperties": false
            },
            "maxItems": 1000
          }
        },
        "required": [
          "id",
          "relationship",
          "signals"
        ],
        "additionalProperties": false
      },
      "maxItems": 1000
    },
    "as_of": {
      "type": "string",
      "format": "date"
    }
  },
  "required": [
    "rows",
    "as_of"
  ],
  "additionalProperties": false
}
```

**Output contract:** {"type":"object","required":["rows","policy","independent_verification"]}

**Limitations:** Caller labels and source references are not independently verified. No buyer or budget confirmation or contact authority.

Run: `machines outreach_signal_review examples/signals.json` from a cloned repository. HTTP: `POST /api/run/outreach_signal_review` with body `{"inputs": <example object>}`. Remote MCP: invoke the tool named `outreach_signal_review` with the example object as arguments.

## opportunity_cost

For founders, engineering teams and analysts: compare mutually exclusive next actions under explicit conditional cash, probability, time and incremental cost assumptions. Unknown probability remains unknown, not zero. The calculation is not a forecast or investment recommendation.

**Input example (synthetic):**

```json
{
  "founder_hour_value_usd": "50",
  "rows": [
    {
      "id": "a",
      "source_refs": [
        "synthetic:a"
      ],
      "conditional_net_cash_usd": "1000",
      "founder_hours": "2",
      "incremental_execution_cost_usd": "10",
      "scenario_probability": "0.5",
      "days_to_cash": 7
    }
  ]
}
```

**Input schema:**

```json
{
  "type": "object",
  "properties": {
    "rows": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {
            "type": "string"
          },
          "source_refs": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "maxItems": 1000
          },
          "conditional_net_cash_usd": {
            "type": [
              "string",
              "integer",
              "null"
            ]
          },
          "founder_hours": {
            "type": [
              "string",
              "integer",
              "null"
            ]
          },
          "incremental_execution_cost_usd": {
            "type": [
              "string",
              "integer",
              "null"
            ]
          },
          "scenario_probability": {
            "type": [
              "string",
              "integer",
              "null"
            ]
          },
          "days_to_cash": {
            "type": [
              "integer",
              "null"
            ]
          }
        },
        "required": [
          "id",
          "source_refs",
          "conditional_net_cash_usd",
          "founder_hours",
          "incremental_execution_cost_usd"
        ],
        "additionalProperties": false
      },
      "maxItems": 1000
    },
    "founder_hour_value_usd": {
      "type": [
        "string",
        "integer"
      ]
    }
  },
  "required": [
    "rows",
    "founder_hour_value_usd"
  ],
  "additionalProperties": false
}
```

**Output contract:** {"type":"object","required":["rows","basis","independent_verification"]}

**Limitations:** Caller probabilities are uncalibrated; not a forecast or actual cash.

Run: `machines opportunity_cost examples/economics.json` from a cloned repository. HTTP: `POST /api/run/opportunity_cost` with body `{"inputs": <example object>}`. Remote MCP: invoke the tool named `opportunity_cost` with the example object as arguments.

## parse_document

Normalize supplied HTML, JSON or text into a source snapshot and SHA-256 digests. No network fetch.

```json
{
  "url": "https://example.com/report",
  "media_type": "text/html",
  "text": "<h1>Research report</h1><p>Revenue grew 12%.</p><script>ignore_me()</script>"
}
```

Caller-provided URL is a label, not proof of origin. Lightweight extraction, not PDF parsing or browser rendering. Run via CLI, REST or MCP using the same name. Full schema in the Machine Spec.

## entity_candidates

Find reviewable entity matches using name similarity, supplied domain and legal identifiers.

```json
{
  "records": [
    {
      "id": "a",
      "name": "Example Labs",
      "domain": "example.com"
    },
    {
      "id": "b",
      "name": "Example Labs Inc",
      "domain": "example.com"
    },
    {
      "id": "c",
      "name": "Another Company"
    }
  ],
  "threshold": 0.8
}
```

Uncalibrated string similarity; does not establish legal identity or merge records. Run via CLI, REST or MCP using the same name. Full schema in the Machine Spec.

## vector_retrieval

Rank supplied embedding vectors by cosine similarity with deterministic tie-breaking.

```json
{
  "query": [
    1,
    0
  ],
  "vectors": [
    [
      0,
      1
    ],
    [
      1,
      0
    ],
    [
      0.8,
      0.2
    ]
  ],
  "limit": 2
}
```

No embedding generation or semantic truth verification. Caller-supplied provenance not verified. Run via CLI, REST or MCP using the same name. Full schema in the Machine Spec.

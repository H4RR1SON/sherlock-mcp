# Response Formats

This document describes the data structures returned by Sherlock MCP tools.

## Search Response

All search tools (`search_by_email`, `search_by_domain`, `search_by_ip`, etc.) return the same response format.

### Schema

```json
{
  "success": true,
  "total": 1234,
  "returned": 20,
  "results": [
    {
      "victim_id": "string",
      "folder_name": "string",
      "ip_address": "string | null",
      "country_code": "string | null",
      "stealer_type": "string",
      "created_at": "ISO 8601 timestamp",
      "stats": {
        "credential_count": 0,
        "email_count": 0,
        "history_count": 0,
        "cookie_count": 0,
        "credit_card_count": 0,
        "crypto_wallet_count": 0,
        "domain_count": 0,
        "error_count": 0,
        "autofill_count": 0
      }
    }
  ],
  "next_cursor": "string | null",
  "prev_cursor": "string | null",
  "query_time_ms": 123.45,
  "pivots": ["string"]
}
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether the request succeeded |
| `total` | integer | Total number of matching results |
| `returned` | integer | Number of results in this response |
| `results` | array | Array of victim objects |
| `next_cursor` | string | Cursor for next page (null if no more) |
| `prev_cursor` | string | Cursor for previous page (null if first) |
| `query_time_ms` | float | Query execution time in milliseconds |
| `pivots` | array | Related search suggestions |

### Victim Object

| Field | Type | Description |
|-------|------|-------------|
| `victim_id` | string | Unique identifier for the victim |
| `folder_name` | string | Original log folder name |
| `ip_address` | string | Victim's IP at infection time |
| `country_code` | string | ISO country code (may be null) |
| `stealer_type` | string | Malware family that infected victim |
| `created_at` | string | ISO 8601 timestamp of log ingestion |
| `stats` | object | Aggregated statistics |

### Stats Object

| Field | Type | Description |
|-------|------|-------------|
| `credential_count` | integer | Number of stolen credentials |
| `email_count` | integer | Number of email addresses found |
| `history_count` | integer | Number of browser history entries |
| `cookie_count` | integer | Number of stolen cookies |
| `credit_card_count` | integer | Number of credit cards found |
| `crypto_wallet_count` | integer | Number of crypto wallets found |
| `domain_count` | integer | Number of unique domains |
| `error_count` | integer | Number of parsing errors |
| `autofill_count` | integer | Number of autofill entries |

### Example Response

```json
{
  "success": true,
  "total": 4967,
  "returned": 3,
  "results": [
    {
      "victim_id": "8_O6F5sBHM2h1F-QYeI6",
      "folder_name": "QLogs_Offical_90",
      "ip_address": "103.137.35.245",
      "country_code": null,
      "stealer_type": "Browser Generic",
      "created_at": "2025-12-13T12:33:03.015149+00:00",
      "stats": {
        "credential_count": 883,
        "email_count": 62,
        "history_count": 24028,
        "cookie_count": 20991,
        "credit_card_count": 0,
        "crypto_wallet_count": 0,
        "domain_count": 2145,
        "error_count": 0,
        "autofill_count": 8687
      }
    }
  ],
  "next_cursor": "eyJzb3J0IjogWzE3NjU2MjkxODIwOTMsICJzdk80RjVzQkhNMmgxRi1RZzlZYSJdfQ==",
  "prev_cursor": null,
  "query_time_ms": 40709.51,
  "pivots": [
    "www.example.com",
    "mail.google.com"
  ]
}
```

---

## Victim Profile Response

Returned by `get_victim_profile`.

### Schema

```json
{
  "victim_id": "string",
  "folder_name": "string",
  "ip_address": "string | null",
  "country_code": "string | null",
  "stealer_type": "string",
  "created_at": "ISO 8601 timestamp",
  "stats": { ... },
  "emails": ["string"],
  "domains": ["string"],
  "usernames": ["string"],
  "system_info": {
    "os": "string",
    "computer_name": "string",
    "username": "string",
    "hardware_id": "string"
  }
}
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `victim_id` | string | Unique identifier |
| `folder_name` | string | Original log folder name |
| `ip_address` | string | IP at infection time |
| `country_code` | string | ISO country code |
| `stealer_type` | string | Malware family |
| `created_at` | string | ISO 8601 timestamp |
| `stats` | object | Same as search response |
| `emails` | array | Email addresses found (if requested) |
| `domains` | array | Domains with credentials (if requested) |
| `usernames` | array | Usernames found (if requested) |
| `system_info` | object | System information (if requested) |

---

## Credentials Response

Returned by `get_victim_credentials`.

### Schema

```json
{
  "victim_id": "string",
  "total": 123,
  "returned": 50,
  "offset": 0,
  "limit": 50,
  "has_more": true,
  "credentials": [
    {
      "url": "string",
      "domain": "string",
      "username": "string",
      "password": "string",
      "browser": "string | null",
      "created_at": "ISO 8601 timestamp | null"
    }
  ]
}
```

### Credential Object

| Field | Type | Description |
|-------|------|-------------|
| `url` | string | Full URL of the login page |
| `domain` | string | Domain extracted from URL |
| `username` | string | Stolen username/email |
| `password` | string | Stolen password |
| `browser` | string | Browser the credential was stolen from |
| `created_at` | string | When the credential was saved |

### Example Response

```json
{
  "victim_id": "8_O6F5sBHM2h1F-QYeI6",
  "total": 883,
  "returned": 2,
  "offset": 0,
  "limit": 2,
  "has_more": true,
  "credentials": [
    {
      "url": "https://accounts.google.com/signin",
      "domain": "accounts.google.com",
      "username": "user@gmail.com",
      "password": "secretpassword123",
      "browser": "Chrome",
      "created_at": "2025-12-10T08:30:00+00:00"
    },
    {
      "url": "https://www.facebook.com/login",
      "domain": "www.facebook.com",
      "username": "user@gmail.com",
      "password": "anotherpassword",
      "browser": "Chrome",
      "created_at": "2025-12-09T14:22:00+00:00"
    }
  ]
}
```

---

## Cookies Response

Returned by `get_victim_cookies`.

### Schema

```json
{
  "victim_id": "string",
  "total": 123,
  "returned": 50,
  "offset": 0,
  "limit": 50,
  "has_more": true,
  "cookies": [
    {
      "domain": "string",
      "name": "string",
      "value": "string",
      "path": "string",
      "expires": "ISO 8601 timestamp | null",
      "secure": true,
      "http_only": true,
      "browser": "string | null"
    }
  ]
}
```

### Cookie Object

| Field | Type | Description |
|-------|------|-------------|
| `domain` | string | Cookie domain |
| `name` | string | Cookie name |
| `value` | string | Cookie value |
| `path` | string | Cookie path |
| `expires` | string | Expiration timestamp |
| `secure` | boolean | Secure flag |
| `http_only` | boolean | HttpOnly flag |
| `browser` | string | Browser the cookie was stolen from |

### Example Response

```json
{
  "victim_id": "8_O6F5sBHM2h1F-QYeI6",
  "total": 20991,
  "returned": 2,
  "offset": 0,
  "limit": 2,
  "has_more": true,
  "cookies": [
    {
      "domain": ".google.com",
      "name": "SID",
      "value": "g.a000abc123...",
      "path": "/",
      "expires": "2027-01-15T00:00:00+00:00",
      "secure": true,
      "http_only": true,
      "browser": "Chrome"
    },
    {
      "domain": ".facebook.com",
      "name": "c_user",
      "value": "100012345678",
      "path": "/",
      "expires": "2026-03-20T00:00:00+00:00",
      "secure": true,
      "http_only": false,
      "browser": "Chrome"
    }
  ]
}
```

---

## History Response

Returned by `get_victim_history`.

### Schema

```json
{
  "victim_id": "string",
  "total": 123,
  "returned": 50,
  "offset": 0,
  "limit": 50,
  "has_more": true,
  "history": [
    {
      "url": "string",
      "title": "string",
      "visit_count": 1,
      "last_visit": "ISO 8601 timestamp",
      "browser": "string | null"
    }
  ]
}
```

### History Entry Object

| Field | Type | Description |
|-------|------|-------------|
| `url` | string | Visited URL |
| `title` | string | Page title |
| `visit_count` | integer | Number of visits |
| `last_visit` | string | Last visit timestamp |
| `browser` | string | Browser the history was stolen from |

### Example Response

```json
{
  "victim_id": "8_O6F5sBHM2h1F-QYeI6",
  "total": 24028,
  "returned": 2,
  "offset": 0,
  "limit": 2,
  "has_more": true,
  "history": [
    {
      "url": "https://www.google.com/search?q=weather",
      "title": "weather - Google Search",
      "visit_count": 5,
      "last_visit": "2025-12-12T16:45:00+00:00",
      "browser": "Chrome"
    },
    {
      "url": "https://mail.google.com/mail/u/0/",
      "title": "Gmail",
      "visit_count": 142,
      "last_visit": "2025-12-12T18:30:00+00:00",
      "browser": "Chrome"
    }
  ]
}
```

---

## Error Responses

When a request fails, the tool returns an error message string:

```
Domain search failed (401): Invalid token
```

Common error codes:

| Code | Description |
|------|-------------|
| `401` | Invalid or expired token |
| `403` | Insufficient permissions |
| `404` | Resource not found |
| `429` | Rate limit exceeded |
| `500` | Internal server error |
| `502` | Upstream API error |
| `504` | Request timeout |


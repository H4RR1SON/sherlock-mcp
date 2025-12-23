# Usage Examples

This document provides practical examples of using the Sherlock MCP tools.

## Basic Search Workflow

### 1. Search for Compromised Emails

Find if any credentials for a specific email have been compromised:

```
search_by_email(email="user@example.com", exact=true)
```

### 2. Get Victim Details

Once you have a `victim_id` from search results, retrieve detailed information:

```
get_victim_profile(victim_id="8_O6F5sBHM2h1F-QYeI6", include=["all"])
```

### 3. Get Stolen Credentials

Retrieve the actual credentials stolen from a victim:

```
get_victim_credentials(victim_id="8_O6F5sBHM2h1F-QYeI6", limit=100)
```

---

## Domain Monitoring

### Check Corporate Domain Exposure

Find all victims with credentials for your organization's domain:

```
search_by_domain(domain="yourcompany.com", limit=100)
```

### Filter Credentials by Domain

Get only credentials for a specific service:

```
get_victim_credentials(
    victim_id="8_O6F5sBHM2h1F-QYeI6",
    domain="yourcompany.com"
)
```

---

## Threat Intelligence

### Track Stealer Campaigns

Search for victims infected by a specific malware family:

```
search_by_stealer(stealer_type="LummaC2", limit=50)
```

### Geographic Analysis

Find compromised systems in a specific region:

```
search_by_country(country_code="US", limit=50)
```

### IP-Based Investigation

Investigate a suspicious IP address:

```
search_by_ip(ip_address="192.168.1.100")
```

---

## Credential Breach Analysis

### Password Reuse Detection

Check if a specific password appears in breach data:

```
search_by_password(password="CommonPassword123")
```

### Username Investigation

Find all compromises associated with a username:

```
search_by_username(username="johndoe")
```

---

## Session Hijacking Analysis

### Get Active Cookies

Retrieve cookies that may still be valid for session hijacking:

```
get_victim_cookies(
    victim_id="8_O6F5sBHM2h1F-QYeI6",
    domain="accounts.google.com"
)
```

---

## Pagination

### Initial Search

```
search_by_domain(domain="gmail.com", limit=20)
```

Response includes:
```json
{
  "total": 4967,
  "returned": 20,
  "next_cursor": "eyJzb3J0IjogWzE3NjU2MjkxODIwOTMsICJzdk80RjVzQkhNMmgxRi1RZzlZYSJdfQ=="
}
```

### Get Next Page

```
search_by_domain(
    domain="gmail.com",
    limit=20,
    cursor="eyJzb3J0IjogWzE3NjU2MjkxODIwOTMsICJzdk80RjVzQkhNMmgxRi1RZzlZYSJdfQ=="
)
```

### Paginate Credentials

For large credential sets, use offset pagination:

```
# First page
get_victim_credentials(victim_id="abc123", offset=0, limit=100)

# Second page
get_victim_credentials(victim_id="abc123", offset=100, limit=100)

# Third page
get_victim_credentials(victim_id="abc123", offset=200, limit=100)
```

---

## Common Investigation Patterns

### Full Victim Analysis

1. **Search** - Find victims matching your criteria
2. **Profile** - Get overview with `get_victim_profile`
3. **Credentials** - Extract stolen logins
4. **Cookies** - Check for active sessions
5. **History** - Understand victim behavior

### Example Conversation

```
User: Check if any credentials for acme.com have been compromised

# Tools Reference

This document provides detailed documentation for all available MCP tools in the Sherlock server.

## Search Tools

All search tools return paginated results. Use the `cursor` parameter from the response to fetch additional pages.

---

### `search_by_email`

Search for victims by email address or username.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `email` | string | ✅ | - | Email address to search for |
| `exact` | boolean | ❌ | `false` | Only return exact matches |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_email(email="user@example.com", limit=10)
```

---

### `search_by_domain`

Search for victims with credentials on a specific domain.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `domain` | string | ✅ | - | Domain to search (e.g., `example.com`) |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_domain(domain="gmail.com", limit=5)
```

---

### `search_by_ip`

Search for victims by their IP address at time of infection.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `ip_address` | string | ✅ | - | IP address to search |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_ip(ip_address="192.168.1.1", limit=10)
```

---

### `search_by_username`

Search for victims by username or login name.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `username` | string | ✅ | - | Username to search |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_username(username="johndoe", limit=10)
```

---

### `search_by_password`

Search for victims by password. Use this to check if a specific password has been compromised.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `password` | string | ✅ | - | Password to search |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_password(password="P@ssw0rd123", limit=5)
```

---

### `search_text`

Broad text search across all indexed fields.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `query` | string | ✅ | - | Text to search |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_text(query="acme corp", limit=10)
```

---

### `search_by_country`

Search for victims by country of origin (based on IP geolocation).

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `country_code` | string | ✅ | - | ISO 3166-1 alpha-2 country code |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_country(country_code="US", limit=10)
```

**Common Country Codes:**
- `US` - United States
- `GB` - United Kingdom
- `DE` - Germany
- `FR` - France
- `AU` - Australia
- `CA` - Canada

---

### `search_by_stealer`

Search for victims infected by a specific stealer malware family.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `stealer_type` | string | ✅ | - | Stealer family name |
| `limit` | integer | ❌ | `20` | Maximum results (1-100) |
| `cursor` | string | ❌ | `null` | Pagination cursor |

**Example:**
```
search_by_stealer(stealer_type="LummaC2", limit=10)
```

**Common Stealer Families:**
- `LummaC2`
- `RedLine`
- `Raccoon`
- `Vidar`
- `StealC`
- `Browser Generic`

---

## Victim Detail Tools

These tools retrieve detailed information for a specific victim. You must first obtain a `victim_id` from one of the search tools.

---

### `get_victim_profile`

Get comprehensive profile information for a victim.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `victim_id` | string | ✅ | - | Victim ID from search results |
| `include` | array | ❌ | `null` | Fields to include |

**Include Options:**
- `emails` - Email addresses found
- `domains` - Domains with credentials
- `usernames` - Usernames found
- `system_info` - System information
- `all` - Include everything

**Example:**
```
get_victim_profile(victim_id="abc123", include=["emails", "system_info"])
```

---

### `get_victim_credentials`

Get stolen credentials for a victim.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `victim_id` | string | ✅ | - | Victim ID from search results |
| `domain` | string | ❌ | `null` | Filter by domain |
| `offset` | integer | ❌ | `0` | Pagination offset |
| `limit` | integer | ❌ | `50` | Maximum results (1-200) |

**Example:**
```
get_victim_credentials(victim_id="abc123", domain="gmail.com", limit=20)
```

---

### `get_victim_cookies`

Get stolen browser cookies for a victim.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `victim_id` | string | ✅ | - | Victim ID from search results |
| `domain` | string | ❌ | `null` | Filter by domain |
| `offset` | integer | ❌ | `0` | Pagination offset |
| `limit` | integer | ❌ | `50` | Maximum results (1-200) |

**Example:**
```
get_victim_cookies(victim_id="abc123", domain="facebook.com", limit=20)
```

---

### `get_victim_history`

Get browser history for a victim.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `victim_id` | string | ✅ | - | Victim ID from search results |
| `offset` | integer | ❌ | `0` | Pagination offset |
| `limit` | integer | ❌ | `50` | Maximum results (1-200) |

**Example:**
```
get_victim_history(victim_id="abc123", limit=100)
```


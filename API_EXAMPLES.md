# API Usage Examples

This document provides practical examples of using the DACH Trends API.

## Base URL

```
http://localhost:8000
```

## Authentication

No authentication required for local development.

## Examples

### 1. Get Latest Trends

**Request:**
```bash
curl http://localhost:8000/api/trends/latest?limit=10
```

**Response:**
```json
{
  "count": 10,
  "date": "2025-11-06",
  "trends": [
    {
      "id": 1,
      "keyword": "Dubai Chocolate",
      "source": "google_trends",
      "country": "DE",
      "volume": 15000,
      "industry": "Food & Beverage",
      "is_spike": true,
      "date": "2025-11-06"
    }
  ]
}
```

### 2. Filter by Source

**Get only Twitter trends:**
```bash
curl http://localhost:8000/api/trends/latest?source=twitter&limit=20
```

**Get only Google Trends:**
```bash
curl http://localhost:8000/api/trends/latest?source=google_trends
```

### 3. Filter by Industry

**Get Technology trends:**
```bash
curl http://localhost:8000/api/trends/latest?industry=Technology
```

**Get Food & Beverage trends:**
```bash
curl "http://localhost:8000/api/trends/latest?industry=Food%20%26%20Beverage"
```

### 4. Get Historical Data

**Last 7 days:**
```bash
curl http://localhost:8000/api/trends/history?days=7
```

**Last 30 days from Twitter:**
```bash
curl http://localhost:8000/api/trends/history?days=30&source=twitter
```

**Response:**
```json
{
  "days": 7,
  "count": 450,
  "dates": ["2025-11-06", "2025-11-05", "2025-11-04"],
  "trends_by_date": {
    "2025-11-06": [
      {
        "keyword": "Dubai Chocolate",
        "source": "twitter",
        "volume": 1200
      }
    ]
  }
}
```

### 5. Get Trends for Specific Date

```bash
curl http://localhost:8000/api/trends/2025-11-06
```

### 6. Get Spike Events

**Recent spikes:**
```bash
curl http://localhost:8000/api/spikes?days=7
```

**Response:**
```json
{
  "days": 7,
  "count": 5,
  "spikes": [
    {
      "keyword": "dubai chocolate",
      "platforms": ["twitter", "reddit", "google_trends"],
      "spike_score": 45.8,
      "detected_at": "2025-11-06",
      "description": "Dubai chocolate is trending due to viral social media posts..."
    }
  ]
}
```

### 7. Get Analytics

```bash
curl http://localhost:8000/api/analytics?days=7
```

**Response:**
```json
{
  "period": {
    "days": 7,
    "start_date": "2025-10-30",
    "end_date": "2025-11-06"
  },
  "summary": {
    "total_trends": 1250,
    "unique_keywords": 890,
    "spike_events": 12,
    "top_industry": "Technology"
  },
  "by_industry": {
    "Technology": 350,
    "Food & Beverage": 280,
    "Entertainment & Media": 220
  },
  "by_source": {
    "google_trends": 400,
    "twitter": 350,
    "reddit": 250
  }
}
```

### 8. Get Available Sources

```bash
curl http://localhost:8000/api/sources
```

### 9. Get Available Industries

```bash
curl http://localhost:8000/api/industries
```

### 10. Trigger Manual Collection (Testing)

```bash
curl -X POST http://localhost:8000/api/collect
```

## Python Examples

### Using requests library

```python
import requests

# Get latest trends
response = requests.get('http://localhost:8000/api/trends/latest', 
                       params={'limit': 50, 'source': 'twitter'})
trends = response.json()

print(f"Found {trends['count']} trends")
for trend in trends['trends'][:5]:
    print(f"- {trend['keyword']} ({trend['source']})")
```

### Get spikes and analyze

```python
import requests

# Get spike events
response = requests.get('http://localhost:8000/api/spikes', 
                       params={'days': 7})
data = response.json()

print(f"Detected {data['count']} spikes:")
for spike in data['spikes']:
    print(f"\n🔥 {spike['keyword']}")
    print(f"   Score: {spike['spike_score']}")
    print(f"   Platforms: {', '.join(spike['platforms'])}")
    print(f"   {spike.get('description', '')}")
```

## JavaScript/Fetch Examples

### Get latest trends

```javascript
fetch('http://localhost:8000/api/trends/latest?limit=20')
  .then(response => response.json())
  .then(data => {
    console.log(`Found ${data.count} trends`);
    data.trends.forEach(trend => {
      console.log(`${trend.keyword} - ${trend.source}`);
    });
  });
```

### Get analytics with async/await

```javascript
async function getAnalytics() {
  const response = await fetch('http://localhost:8000/api/analytics?days=7');
  const data = await response.json();
  
  console.log('Analytics Summary:');
  console.log(`Total Trends: ${data.summary.total_trends}`);
  console.log(`Unique Keywords: ${data.summary.unique_keywords}`);
  console.log(`Spike Events: ${data.summary.spike_events}`);
  
  return data;
}

getAnalytics();
```

## Rate Limiting

Currently no rate limiting in place. For production deployment, consider adding rate limiting via API Gateway or Nginx.

## Error Handling

The API returns standard HTTP status codes:

- **200**: Success
- **400**: Bad Request (invalid parameters)
- **404**: Not Found
- **500**: Internal Server Error

**Example error response:**
```json
{
  "detail": "Invalid date format. Use YYYY-MM-DD"
}
```

## Pagination

For large datasets, use the `limit` parameter:

```bash
# Get first 100 trends
curl http://localhost:8000/api/trends/latest?limit=100

# Maximum is 200
curl http://localhost:8000/api/trends/latest?limit=200
```

## Interactive API Documentation

Visit http://localhost:8000/docs for:
- Interactive API explorer
- Request/response schemas
- Try endpoints directly in browser

---

**Need more examples?** Check out the main README.md or open an issue!


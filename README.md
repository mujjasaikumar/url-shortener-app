# URL Shortener System – Design, Implementation, and Deployment

## Abstract

The URL Shortener is a full-stack web application designed to generate compact, unique, and shareable URLs for long web addresses. The system focuses on performance, scalability, and security by combining a cache-first redirect strategy, strict rate limiting, and containerized deployment. The application was developed locally and deployed to a production server using Docker and a reverse proxy, demonstrating an end-to-end software engineering workflow suitable for real-world use.

---

## Project Description

The project provides a centralized service that converts long URLs into short, 5 chars fixed-length alphanumeric links. Each generated short URL redirects users to the original resource with minimal latency. The application is designed to handle a large number of read operations efficiently, while preventing abuse through controlled request limits. The frontend offers a simple user interface for generating short URLs, while the backend manages persistence, caching, validation, and redirection logic.

---

## Table of Contents

- [Requirement Gathering](#requirement-gathering)
- [Usage Estimation (Guestimation)](#usage-estimation-guestimation)
- [Storage Estimation](#storage-estimation)
- [System Architecture](#system-architecture)
- [Class Design Overview](#class-design-overview)
- [Database Schema Design](#database-schema-design)
- [URL Shortening Flow](#url-shortening-flow)
- [URL Redirection Flow](#url-redirection-flow)
- [Local Development & Testing](#technologies-used)
- [Local Setup & Testing](#️-local-setup--testing)
- [Scalability](#-scalability)
- [Conclusion](#conclusion)
- [Live Demo Link](#author)

## Requirement Gathering

### Functional Requirements

- Accept valid HTTP and HTTPS URLs from users
- Generate unique 5-character alphanumeric short codes
- Redirect short URLs to the corresponding original URLs
- Store URL mappings persistently in a database
- Cache frequently accessed URLs for faster redirection
- Enforce rate limits for URL creation and redirection
- Handle invalid, expired, or inactive URLs gracefully

### Non-Functional Requirements

- Low latency redirection performance
- Scalability for high read traffic
- Secure handling of user input
- Fault tolerance in case of cache failure
- Containerized and reproducible deployment
- Maintainability and clear separation of concerns

---

## Pre-Development Analysis & System Considerations

This section documents the analytical groundwork performed before implementation. It includes usage estimation, short-code design analysis, storage projections, and requirement definition to justify architectural decisions.

---

## Usage Estimation (Guestimation)

### Assumptions
- Average users per day: **100**
- URLs created per user per day: **2**
- URL expiration duration: **365 days**

### Estimated Load
- URLs per day:  
  `100 × 2 = 200`
- URLs per month:  
  `200 × 30 = 6,000`
- URLs per year:  
  `6,000 × 365 ≈ 2,190,000 ≈ 2.2 million`

---

## Short Code Design & Combinatorics

### Character Set
- Uppercase letters (A–Z): 26  
- Lowercase letters (a–z): 26  
- Digits (0–9): 10  

**Total character set size = 62 (Base62)**

### Possible Combinations
| Code Length | Combinations |
|------------|--------------|
| 4 characters | 62⁴ ≈ 14.7 million |
| 5 characters | 62⁵ ≈ 916 million |
| 6 characters | 62⁶ ≈ 56.8 billion |

### Scalability Scenario
If the system scales to:
- 1,000 users per day
- 5 URLs per user per day

Then:
  **1,000 × 5 × 30 × 365 ≈ 54.75 million URLs/year**


**Design Decision:**  
A **5-character Base62 short code** provides approximately **16× buffer capacity** beyond projected growth while keeping URLs compact and user-friendly.

---

## Storage Estimation

### Assumptions
- 1 character = 1 byte (ASCII / UTF-8)
- Primary key type: **BIGINT (8 bytes)** for long-term scalability

### Storage Breakdown (2.2 million records)

| Component | Estimated Size |
|---------|----------------|
| Short code (5 chars) | 11 MB |
| Original URL (150 chars max) | 330 MB |
| Created timestamp | 41.8 MB |
| Expiry timestamp | 41.8 MB |
| Primary key (BIGINT) | 17.6 MB |
| **Total raw data** | **~422 MB** |

### Final Estimate
| Category | Size |
|--------|------|
| Raw data | ~0.41 GB/year |
| With indexes & overhead | ~0.8 – 1.2 GB/year |

This comfortably fits within the constraint of **8 GB RAM and 100 GB disk storage**.

---


## System Architecture

The application follows a layered architecture with clear responsibility boundaries.

- **Frontend Layer**: Provides a web interface for users to submit URLs and receive shortened links.
- **Reverse Proxy Layer**: Handles HTTPS termination, routing, and static file serving.
- **Backend Layer**: Implements API endpoints, business logic, caching, and database access.
- **Data Layer**: Stores URL mappings and metadata.
- **Cache Layer**: Optimizes redirection performance and supports rate limiting.

---

## Class Design Overview

### Core Components

- **ShortURL Model**
  - Represents a URL mapping entity
  - Stores short code, original URL, status, and expiration

- **Shorten Service**
  - Generates unique short codes
  - Persists records in the database

- **Redirect Service**
  - Resolves short codes
  - Validates active and non-expired URLs

- **Cache Service**
  - Stores and retrieves URLs from Redis
  - Reduces database load during redirects

- **Rate Limit Middleware**
  - Intercepts incoming requests
  - Applies request limits based on client IP and endpoint

- **Class Diagram**
  - ![ClassDiagram](./URL%20shortener%20Class%20Diagram.png)

---

## Database Schema Design

### Table: short_urls

| Column Name   | Data Type   | Description                                  |
|--------------|------------|----------------------------------------------|
| id           | BIGINT     | Primary key                                  |
| short_code   | VARCHAR(5) | Unique short identifier                      |
| original_url | TEXT       | Original long URL                            |
| is_active    | BOOLEAN    | Indicates whether the URL is active          |
| created_at  | TIMESTAMP  | Record creation time                         |
| expires_at  | TIMESTAMP  | Optional expiration time                    |

Indexes are applied on the `short_code` column to ensure fast lookups during redirection.

---

## Feature Development Process

1. Database schema was designed and versioned using Alembic migrations  
2. Backend API was implemented using FastAPI  
3. Short code generation logic was added with collision checks  
4. Redis caching was integrated for redirect optimization  
5. Rate limiting middleware was implemented using Redis  
6. Frontend UI was built using React and Vite  
7. CORS handling and environment-specific configuration were added  
8. Full application was containerized using Docker  
9. Reverse proxy and HTTPS were configured using Caddy  

---

## URL Shortening Flow
   
   ![URL Shortening Flow](./Sequence%20Diagram%20URL%20Shortening%20Flow.png)

## URL Redirection Flow

1. Client requests a short URL  
2. Application checks Redis cache for the short code  
3. If found, user is redirected immediately  
4. If not found, database is queried  
5. Result is cached in Redis  
6. User is redirected to the original URL  

This cache-first approach ensures optimal performance for frequently accessed links.

   ![URL Redirection Flow](./Sequence%20Diagram%20URL%20Redirection%20Flow%20(Cache-First).png)

---

## Deployment Flow

1. Frontend application is built into static assets  
2. Backend application is packaged as a Docker container  
3. PostgreSQL and Redis run as isolated containers  
4. Caddy reverse proxy routes requests and manages TLS  
5. Services communicate through a private Docker network  
6. Domain name points directly to the production server  

---

## Technologies Used

### Backend
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- Redis
- Uvicorn

### Frontend
- React
- Vite
- JavaScript
- CSS

### Infrastructure
- Docker
- Docker Compose
- Caddy
- Linux Server Environment

---

## Security Considerations

- Rate limiting to prevent abuse
    ![Rate Limiting Flow](./Sequence%20Diagram%20Rate%20Limiting.png)
- No direct exposure of database or cache ports
- HTTPS enforced through reverse proxy
- Environment variables used for sensitive configuration

---

## 🛠️ Local Setup & Testing

### Prerequisites
- Git, Docker & Docker Compose
- Node.js (v18+), npm/yarn

### 1. Clone & Setup
```bash
git clone https://github.com/mujjasaikumar/url-shortener-app.git
cd url-shortener
```

### 2. Backend .env (backend/.env)
```bash
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/urlshort
REDIS_HOST=redis
BASE_URL=http://localhost:8000
DEFAULT_EXPIRY_DAYS=365
```

### 3. Frontend .env (frontend/.env.local)
```bash
VITE_API_BASE_URL=http://localhost:8000
```

### 4. Start Services
```bash
docker compose up -d --build
```

### 5. Run Migrations
```bash
docker exec -it urlshortener-backend-1 bash -c "cd backend && alembic upgrade head"
```

### 6. Verify
```bash
Backend: http://localhost:8000/health
Frontend: http://localhost:5173
```

### 🧪 API Test
```bash
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"original_url":"https://example.com"}'
Test redirect: http://localhost:8000/<short_code>
```

## 📈 Scalability

- 916M short codes (Base62, 5 chars)
- Read-heavy optimized
- Redis safe (DB = source of truth)
- Horizontal scaling ready

## Conclusion

The URL Shortener project demonstrates the practical application of full-stack development concepts, system design principles, and production deployment strategies. By integrating caching, rate limiting, and containerization, the system achieves high performance and reliability. The project reflects real-world engineering practices and serves as a solid foundation for further scalability and feature expansion.

---

## Author
- [SaiKumar Mujja](https://www.linkedin.com/in/saikumar-mujja/)
---

🌐 [Live Demo](https://utilskit.in/) | 📖 [API Swagger Docs](https://utilskit.in/docs)

---
# MicroAtom

A full-stack multi-platform development framework with unified authentication system.

## Project Structure

```
microatom/
├── backend/          # Python FastAPI backend (MVC)
├── frontend/         # React + TypeScript web client
├── admin/            # React + Ant Design admin panel
├── android/          # Kotlin + Jetpack Compose mobile app
├── ios/              # Swift + SwiftUI mobile app
├── docs/             # Documentation
└── shared/           # Shared resources (API specs, proto files)
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI + SQLAlchemy 2.0 + Pydantic v2 |
| Database | MySQL 8.0 |
| Cache | Redis 7 |
| Message Queue | RabbitMQ 3 |
| Frontend | React 18 + TypeScript + Vite + Zustand |
| Admin | React 18 + TypeScript + Ant Design 5 |
| Android | Kotlin + Jetpack Compose + Hilt |
| iOS | Swift 5.9 + SwiftUI |

## Authentication

- **User Login** (frontend, android, ios): OAuth 2.0 (Google, Facebook)
- **Admin Login**: Username/Password + Google Authenticator (2FA)

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- Android Studio (for Android)
- Xcode 15+ (for iOS)

### Setup

1. Clone the repository and copy environment file:

```bash
cp .env.example .env
```

2. Start infrastructure services:

```bash
docker-compose up -d mysql redis rabbitmq
```

3. Start backend:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

4. Start frontend:

```bash
cd frontend
npm install
npm run dev
```

5. Start admin:

```bash
cd admin
npm install
npm run dev
```

## API Documentation

Once backend is running, visit:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Ports

| Service | Port |
|---------|------|
| Backend API | 8000 |
| Frontend | 3000 |
| Admin | 3001 |
| MySQL | 3306 |
| Redis | 6379 |
| RabbitMQ | 5672 |
| RabbitMQ Management | 15672 |

## License

MIT

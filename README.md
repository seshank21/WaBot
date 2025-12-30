# WaBot - No-Code WhatsApp AI Bot SaaS Platform

## 🚀 Overview

Build AI-powered WhatsApp bots without coding! Connect your phone number, link a Google Drive folder, and let AI handle customer conversations.

## 📁 Project Structure

```
wabot/
├── apps/
│   ├── web/                    # Next.js Dashboard
│   │   └── components/
│   │       └── flow-builder/   # React Flow Visual Builder
│   ├── chat-server/            # Node.js WebSocket Server
│   └── ai-service/             # Python FastAPI (RAG + AI)
├── packages/
│   ├── database/               # Prisma Schema
│   └── shared/                 # Shared Types
└── README.md
```

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js, Tailwind CSS, Shadcn UI |
| Visual Builder | React Flow |
| Backend (Chat) | Node.js, WebSockets |
| Backend (AI) | Python FastAPI, LangChain |
| Database | PostgreSQL, Pinecone |
| Integrations | WhatsApp Cloud API, Google Drive API |

## 🚦 Getting Started

### Prerequisites

- Node.js 18+
- Python 3.11+
- PostgreSQL
- Pinecone account
- Meta Developer account (for WhatsApp)

### Installation

```bash
# Clone and install
pnpm install

# Setup database
pnpm db:generate
pnpm db:push

# Start development
pnpm dev
```

### Environment Variables

Create `.env` files in each app:

```env
# Database
DATABASE_URL=postgresql://...

# AI Service
OPENAI_API_KEY=sk-...
PINECONE_API_KEY=...
PINECONE_INDEX_NAME=wabot-knowledge

# Google Drive
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...

# WhatsApp
WHATSAPP_VERIFY_TOKEN=...
```

## 📚 Documentation

- [Implementation Plan](./docs/implementation_plan.md)
- [Database Schema](./packages/database/prisma/schema.prisma)
- [API Documentation](./apps/ai-service/README.md)

## 📝 License

MIT

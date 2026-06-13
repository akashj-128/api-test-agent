# API Test Agent

Generate API test assets automatically from Swagger/OpenAPI specifications.

## Features

- Swagger/OpenAPI Parser
- Payload Generation
- Test Case Generation
- Excel Export
- Postman Collection
- Query Parameter Support
- Path Parameter Support
- Response Parsing
- Security Payload Generation

## Installation

```bash
pip install -r requirements.txt

https://api-test-agent.onrender.com/ui

-------------------------

- Diagram

# 🏗️ 🚀 API TestGen AI – Architecture  Diagram

```
                ┌──────────────────────────┐
                │        End User           │
                │ Upload Swagger / PDF      │
                └────────────┬─────────────┘
                             │
                             ▼

             ┌────────────────────────────┐
             │        Web UI (HTML)        │
             │ Upload + Generate + Download│
             └────────────┬───────────────┘
                          │
                          ▼

             ┌────────────────────────────┐
             │        FastAPI Backend      │
             │ backend.py                 │
             └────────────┬───────────────┘
                          │
      ┌───────────────────┼───────────────────┐
      │                   │                   │
      ▼                   ▼                   ▼
```

┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│ Swagger Parser │  │   PDF Parser   │  │ Payload Engine │
│ parser.py      │  │ pdf_parser.py  │  │ payload_gen.py │
└────────┬───────┘  └────────┬───────┘  └────────┬───────┘
│                   │                   │
└──────────────┬────┴───────────────────┘
▼

```
      ┌──────────────────────────────┐
      │ Test Case Generator           │
      │ testcase_generator.py         │
      └──────────────┬───────────────┘
                     │
      ┌──────────────┴───────────────┐
      ▼                              ▼
```

┌────────────────────┐       ┌────────────────────┐
│ Excel Export       │       │ Postman Generator  │
│ api_test_cases.xlsx│       │ postman.json       │
└──────────┬─────────┘       └──────────┬─────────┘
│                            │
└──────────────┬─────────────┘
▼

```
         ┌─────────────────────────┐
         │ ZIP Builder             │
         │ api_outputs.zip         │
         └──────────┬──────────────┘
                    │
                    ▼

         ┌─────────────────────────┐
         │ Docker Container        │
         │ Dockerfile              │
         └──────────┬──────────────┘
                    │
                    ▼

         ┌─────────────────────────┐
         │ Render Deployment       │
         │ Live Production App     │
         └─────────────────────────┘
```

Tech Stack:
Frontend → HTML + JS
Backend → FastAPI
Parsing → JSON + PDFPlumber
Output → Excel + Postman + ZIP
Deployment → Docker + Render

 <div align="center">

# 🍽️ K'Osewe Ranalo Restaurant AI Agent

### Smart Restaurant Management & AI-Powered Customer Experience

**An intelligent restaurant web application for K'Osewe Ranalo Foods.**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)
![React](https://img.shields.io/badge/Frontend-React-blue)
![TypeScript](https://img.shields.io/badge/Language-TypeScript-blue)
![MongoDB](https://img.shields.io/badge/Database-MongoDB-green)
![AI](https://img.shields.io/badge/AI-Gemini-orange)

</div>

---

## 📌 1. Project Overview

K'Osewe Ranalo Restaurant AI Agent is an AI-powered restaurant web application designed to improve customer interaction and simplify restaurant operations.

The platform provides an interactive chatbot, digital menu, shopping cart, order requests, and table-booking requests.

Customers can explore restaurant menu items, check prices, ask questions, submit orders, and request table reservations through one platform.

The system connects a React frontend with a Python FastAPI backend, MongoDB database, Excel-based menu data, and Google Gemini AI.

## 🎯 2. Project Objectives

- Provide an intelligent restaurant chatbot.
- Make restaurant menu information easily accessible.
- Simplify food ordering through a digital cart.
- Allow customers to submit table-booking requests.
- Store customer, order, and booking records in MongoDB.
- Improve customer experience through an integrated web platform.

## ✨ 3. Main Features

| Feature | Description |
|---|---|
| 🤖 AI Chatbot | Answers restaurant-related customer questions. |
| 📖 Digital Menu | Displays menu items and prices from Excel data. |
| 🛒 Shopping Cart | Supports adding items and updating quantities. |
| 🧾 Order Management | Saves submitted order requests in MongoDB. |
| 📅 Table Booking | Collects and saves table-booking requests. |
| 👤 Customer Management | Stores customer details associated with requests. |
| 🔗 API Integration | Connects frontend and backend through REST APIs. |
| 📊 Database | Stores operational records using MongoDB. |

## 🛠️ 4. Technology Stack

### Frontend
- React.js
- TypeScript
- Vite
- Tailwind CSS
- Shadcn UI

### Backend
- Python
- FastAPI
- Uvicorn
- Pydantic
- OpenPyXL
- PyMongo

### Database
- MongoDB Atlas
- Excel Workbook

### Artificial Intelligence
- Google Gemini API

## 🏗️ 5. System Architecture

```mermaid
flowchart TD
    A["Customer"] --> B["React + TypeScript Frontend"]
    B --> C["FastAPI Backend"]
    C --> D[("MongoDB Atlas")]
    C --> E["Excel Menu Database"]
    C --> F["Google Gemini AI"]
    D --> C
    E --> C
    F --> C
    C --> B
    B --> G["Customer Response"]
```

## 🔄 6. Complete Project Workflow

```mermaid
flowchart TD
    A([Start]) --> B["Customer Opens Website"]
    B --> C["Explore Restaurant Platform"]
    C --> D{"Select Service"}
    D --> E["AI Chatbot"]
    D --> F["Explore Menu"]
    D --> G["Book a Table"]
    E --> H["Send Query to Backend"]
    H --> I["Generate AI Response"]
    I --> C
    F --> J["Load Menu from Excel"]
    J --> K["Display Menu Items"]
    K --> L["Add Items to Cart"]
    L --> M["Calculate Total"]
    M --> N["Submit Order Request"]
    N --> O["Save Order in MongoDB"]
    O --> P["Return Order Reference"]
    G --> Q["Collect Booking Details"]
    Q --> R["Save Booking in MongoDB"]
    R --> S["Return Booking Reference"]
    P --> T([Restaurant Confirmation Required])
    S --> T
```

## 🤖 7. AI Chatbot Workflow

```mermaid
sequenceDiagram
    actor Customer
    participant UI as React Frontend
    participant API as FastAPI Backend
    participant AI as Gemini AI
    participant DB as Restaurant Data

    Customer->>UI: Ask a Question
    UI->>API: Send Chat Message
    API->>DB: Retrieve Relevant Context
    opt Gemini API Configured
        API->>AI: Generate Response
        AI-->>API: Return Answer
    end
    API-->>UI: Send Chat Response
    UI-->>Customer: Display Answer
```

## 📅 8. Table Booking Workflow

```mermaid
flowchart TD
    A["Customer Requests Table"] --> B["Chatbot Identifies Booking Intent"]
    B --> C["Collect Booking Information"]
    C --> D["Validate Required Details"]
    D --> E{"All Details Available?"}
    E -->|No| C
    E -->|Yes| F["Send Request to Backend"]
    F --> G["Save Booking in MongoDB"]
    G --> H["Generate Booking Reference"]
    H --> I["Display Booking Status"]
    I --> J["Pending Restaurant Confirmation"]
```

## 🛒 9. Food Ordering Workflow

```mermaid
flowchart TD
    A["Open Digital Menu"] --> B["Load Menu from Excel"]
    B --> C["Select Food Items"]
    C --> D["Add to Cart"]
    D --> E["Update Quantity"]
    E --> F["Calculate Order Total"]
    F --> G["Submit Order"]
    G --> H["Backend Validates Request"]
    H --> I["Save Order in MongoDB"]
    I --> J["Generate Order Reference"]
    J --> K["Await Restaurant Confirmation"]
```

## 🗄️ 10. Database Structure

The application uses MongoDB Atlas for storing operational information.

Main collections:

| Collection | Purpose |
|---|---|
| `orders` | Stores customer order requests. |
| `bookings` | Stores table-booking requests. |
| `customers` | Stores customer contact information. |
| `chat_sessions` | Stores chatbot session and booking conversation data. |

The Excel workbook `restaurant_database.xlsx` provides menu information to the backend.

## 📂 11. Project Folder Structure

```text
K_Osewe_Ranalo_Restaurant_AI_Agent/
│
├── back/
│   ├── main.py
│   ├── requirements.txt
│   └── .env
│
├── gravy-chat-menu-main/
│   ├── src/
│   │   ├── components/
│   │   └── lib/
│   ├── package.json
│   └── .env
│
├── gravy-insights-ai-main(finale fixed)/
│
├── restaurant_database.xlsx
├── README.md
└── .gitignore
```

## ⚙️ 12. Installation & Setup

### Step 1: Clone Repository

```bash
git clone https://github.com/Vaishnavi-Gogawale/K_Osewe_Ranalo_Restaurant_AI_Agent.git
cd K_Osewe_Ranalo_Restaurant_AI_Agent
```

### Step 2: Backend Setup

```powershell
py -3.12 -m venv back\.venv
.\back\.venv\Scripts\python.exe -m pip install -r back\requirements.txt
```

Configure backend environment variables in `back/.env`.

Start backend:

```powershell
.\back\.venv\Scripts\python.exe -m uvicorn main:app --app-dir back --reload --host 127.0.0.1 --port 8000
```

Backend URLs:

- Health Check: http://127.0.0.1:8000/health
- API Documentation: http://127.0.0.1:8000/docs

### Step 3: Frontend Setup

Open another terminal:

```powershell
cd gravy-chat-menu-main
npm.cmd install
npm.cmd run dev -- --host 127.0.0.1
```

Open the local URL displayed by Vite.

## 🔐 13. Environment Variables & Security

The following backend variables must be configured privately:

| Variable | Purpose |
|---|---|
| `MONGODB_URI` | MongoDB connection string |
| `MONGODB_DB` | Database name |
| `GEMINI_API_KEY` | Gemini API key |
| `GEMINI_MODEL` | Gemini model |
| `EXCEL_DATABASE_PATH` | Excel workbook location |

Frontend API configuration:

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | Backend API base URL |

**Security Guidelines**

- Never upload `.env` files.
- Never expose MongoDB credentials.
- Never commit Gemini API keys.
- Never put private credentials in frontend source code.
- Use hosting-provider environment settings for deployment secrets.
- Keep `.gitignore` configured to exclude secrets and local environments.

## 🚀 14. Deployment Architecture

The project is intended to be deployed using two services.

```mermaid
flowchart TD
    A["Customer Browser"] --> B["Frontend Hosting - Vercel"]
    B --> C["Backend Hosting - Render"]
    C --> D[("MongoDB Atlas")]
    C --> E["Excel Workbook"]
    C --> F["Gemini API"]
```

Deployment requirements:

1. Deploy the FastAPI backend.
2. Configure MongoDB and Gemini environment variables.
3. Ensure the Excel workbook is available to the deployed backend.
4. Deploy the React frontend.
5. Configure the frontend API URL.
6. Configure backend CORS for the deployed frontend domain.
7. Test chatbot, menu, booking, and order workflows.

## 🧪 15. Testing Checklist

- [x] Frontend runs locally.
- [x] Backend runs locally.
- [x] MongoDB connection tested.
- [x] Excel menu data loads.
- [x] Menu prices display.
- [x] Add to Cart functionality tested.
- [x] Cart quantity and total calculation tested.
- [x] Order request submission tested.
- [x] Chatbot conversation tested.
- [x] Booking request submission tested.
- [ ] Production deployment testing.

## ⚠️ 16. Important Notes

- Booking submissions are requests and remain pending until confirmed by the restaurant.
- Order submissions require restaurant confirmation of availability and final details.
- Menu prices and availability should be verified by the restaurant.
- Online payment integration is outside the current project scope.
- Gemini responses require a configured API key and are subject to provider quotas.

## 👩‍💻 17. Project Maintainer

**Vaishnavi Gogawale**

GitHub Repository:

https://github.com/Vaishnavi-Gogawale/K_Osewe_Ranalo_Restaurant_AI_Agent

---

<div align="center">

### 🍽️ K'Osewe Ranalo Restaurant AI Agent

**Making restaurant discovery and customer interaction smarter.**

</div>
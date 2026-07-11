# Setup Instructions

Follow the steps below to run the project on your local machine.

## Requirements

Before you start, make sure you have the following installed:

- Python 3.10 or above
- Node.js (v18 or newer)
- Git

---

## Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/sherlock-candidate-identification.git
cd sherlock-candidate-identification
```

---

## Backend Setup

Move into the backend folder.

```bash
cd backend
```

Create a virtual environment.

```bash
python -m venv venv
```

Activate it.

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

Install the required packages.

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a file called `.env` inside the backend folder.

Add your Groq API key like this:

```
GROQ_API_KEY=your_api_key_here
```

---

## Start the backend

```bash
uvicorn app:app --reload
```

The backend will start on:

```
http://localhost:8000
```

You can also open the API documentation at:

```
http://localhost:8000/docs
```

---

## Frontend Setup

Open another terminal.

Go to the frontend folder.

```bash
cd frontend
```

Install the required packages.

```bash
npm install
```

Start the React application.

```bash
npm run dev
```

The frontend will be available at:

```
http://localhost:5173
```

---

## Running the project

Once both the frontend and backend are running:

- Open the React application in your browser.
- Choose one of the available interview scenarios.
- Start the simulation.
- Watch how the confidence score changes as new interview events are replayed.

---

## If something doesn't work

A few things to check:

- Make sure the backend is running before opening the frontend.
- Verify that the Groq API key is present in the `.env` file.
- If the frontend cannot connect, check that it is calling `http://localhost:8000`.

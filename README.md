# AgroAgent: Multi-Agent Agro-Intelligence System

AgroAgent is a full-stack AI application that provides smart crop recommendations and market intelligence using Google's Gemini 3.1 Flash model with real-time Google Search grounding.

##  Local Setup (localhost)

### Prerequisites
- **Node.js** (v18+)
- **Python** (3.10+)
- **Gemini API Key**: Get one from [Google AI Studio](https://aistudio.google.com/).
- **Firebase Project**: Required for history and authentication.

### 1. Clone & Install
```bash
# Install frontend dependencies
npm install

# Install backend dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY="your_gemini_api_key"
```

### 3. Firebase Configuration
1. Create a project in the [Firebase Console](https://console.firebase.google.com/).
2. Enable **Firestore Database** and **Authentication** (Google provider).
3. Add a **Web App** and copy the configuration.
4. Update `firebase-applet-config.json` with your project's credentials:
   ```json
   {
     "apiKey": "...",
     "authDomain": "...",
     "projectId": "...",
     "appId": "...",
     "firestoreDatabaseId": "(default)"
   }
   ```

### 4. Run the App
```bash
npm run dev
```
- Frontend (Vite): `http://localhost:5173`
- Backend (FastAPI Proxy): `http://localhost:3000` (Access the app here)

---

## Hosting Recommendations

If you want to host your app for free (temporary or hobby use)

### Full-Stack (Frontend + Python Backend)
To keep the Python proxy and potential future backend logic:
- **Railway**: Offers a free trial/hobby tier; very easy to deploy Python + Node.
- **Render**: Good free tier for web services and static sites.
- **Fly.io**: Excellent for containerized apps (FastAPI).

---

##  Architecture
- **Frontend**: React 19, Tailwind CSS, Recharts, Motion.
- **AI**: Gemini 3.1 Flash (Client-side) with Google Search grounding.
- **Backend**: FastAPI (Python) serving as a robust proxy and static file server.
- **Database**: Firebase Firestore for user analysis history.
- **Auth**: Firebase Google Authentication.

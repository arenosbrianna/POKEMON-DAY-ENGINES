# Pokemon Engines Web Frontend - Setup & Run Guide

## 📋 Prerequisites

- **Python 3.8+** (for backend)
- **Node.js 16+** (for frontend)
- **npm or yarn** (package manager)

## 🚀 Quick Start

### Option 1: Automated Setup (Windows PowerShell)

Run the provided startup script:

```powershell
.\start_all.ps1
```

This will:
1. Install backend dependencies
2. Install frontend dependencies
3. Start the FastAPI server (port 8000)
4. Start the React dev server (port 3000)

### Option 2: Manual Setup

#### Backend Setup

```bash
cd pokemon_engines

# Install dependencies
pip install -r requirements.txt

# Start the API server
python api_server.py
```

The backend will be available at `http://localhost:8000`

#### Frontend Setup

```bash
cd pokemon_engines/frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📁 Project Structure

```
pokemon_engines/
├── api_server.py                 # FastAPI backend server
├── requirements.txt              # Python dependencies
├── team_engine.py               # Team generation engine
├── challenger_engine.py         # Challenger selection engine
├── prediction_engine.py         # Battle prediction engine
├── frontend/                    # React TypeScript frontend
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Page views
│   │   ├── services/            # API integration
│   │   ├── stores/              # State management (Zustand)
│   │   ├── types/               # TypeScript types
│   │   ├── App.tsx              # Main app component
│   │   └── main.tsx             # Entry point
│   ├── index.html               # HTML entry point
│   ├── package.json             # Frontend dependencies
│   ├── tsconfig.json            # TypeScript config
│   ├── vite.config.ts           # Vite build config
│   ├── tailwind.config.js       # Tailwind CSS config
│   └── postcss.config.js        # PostCSS config
└── start_all.ps1                # Windows startup script
```

## 🔌 API Endpoints

### Health & Info
- `GET /health` - Health check
- `GET /info` - System information

### Team Engine
- `POST /api/team/generate` - Generate a team
- `GET /api/team/specializations` - Get available specializations
- `GET /api/team/regions` - Get available regions

### Challenger Engine
- `POST /api/challenger/select` - Select challenger team
- `GET /api/challenger/strategies` - Get available strategies

### Battle Prediction
- `POST /api/battle/predict` - Predict battle outcome

## 🎨 Frontend Features

- **Modern UI** - Built with React 18 and Tailwind CSS
- **Type Safety** - Full TypeScript support
- **State Management** - Zustand for global state
- **API Integration** - Axios with React Query
- **Responsive Design** - Mobile-friendly interface
- **Dark Theme** - Pokemon-themed color scheme

## 🛠️ Development

### Environment Variables

Create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000
```

### Build for Production

Frontend:
```bash
cd frontend
npm run build
```

This generates optimized files in `frontend/dist/`

## 🐛 Troubleshooting

### Backend Issues

1. **Port 8000 already in use**
   - Change the port in `api_server.py`: `uvicorn.run(app, host="0.0.0.0", port=8001)`

2. **Module not found errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version: `python --version` (should be 3.8+)

### Frontend Issues

1. **Port 3000 already in use**
   - The dev server will automatically use the next available port

2. **API connection errors**
   - Verify backend is running on `http://localhost:8000`
   - Check the `REACT_APP_API_URL` environment variable

3. **Module not found errors**
   - Clear node_modules: `rm -r node_modules package-lock.json`
   - Reinstall: `npm install`

## 📦 Dependencies

### Backend
- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **pydantic** - Data validation
- **requests** - HTTP client
- **scikit-learn** - Machine learning
- **numpy** - Numerical computing

### Frontend
- **react** - UI library
- **react-router-dom** - Routing
- **axios** - HTTP client
- **zustand** - State management
- **@tanstack/react-query** - Data fetching
- **tailwindcss** - Styling
- **lucide-react** - Icons
- **vite** - Build tool

## 🚢 Deployment

### Deploy Backend
1. Install dependencies on server: `pip install -r requirements.txt`
2. Use production ASGI server (gunicorn, etc.)
3. Configure CORS for your frontend domain

### Deploy Frontend
1. Build: `npm run build`
2. Serve `dist/` folder with a web server (nginx, Apache, etc.)
3. Configure API endpoint for production

## 📝 API Usage Examples

### Generate Team
```bash
curl -X POST http://localhost:8000/api/team/generate \
  -H "Content-Type: application/json" \
  -d '{
    "region": "Hoenn",
    "specialization": "Fire",
    "difficulty": "normal"
  }'
```

### Select Challenger
```bash
curl -X POST http://localhost:8000/api/challenger/select \
  -H "Content-Type: application/json" \
  -d '{
    "gym_leader_team": [...],
    "strategy": "aggressive"
  }'
```

### Predict Battle
```bash
curl -X POST http://localhost:8000/api/battle/predict \
  -H "Content-Type: application/json" \
  -d '{
    "team_a": [...],
    "team_b": [...],
    "team_a_name": "Gym Leader",
    "team_b_name": "Challenger"
  }'
```

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed
3. Check the console/terminal for error messages
4. Review the API server logs

## 📄 License

Part of the Pokemon Day II project.

# Pokemon Engines Frontend - Getting Started Guide

## 🎯 Overview

The Pokemon Engines Frontend is a modern React + TypeScript web application that provides a user-friendly interface for:
- **Team Engine** - Generate strategic Gym Leader teams
- **Challenger Engine** - Select teams that counter Gym Leaders  
- **Battle Prediction** - Predict battle outcomes

## 🚀 Quick Start

### 1. One-Click Start (Recommended)

**Windows:**
```bash
# Navigate to pokemon_engines directory and run:
.\start_all.ps1
# or
start_all.bat
```

This will automatically:
- Install all dependencies
- Start the backend API server (http://localhost:8000)
- Start the frontend dev server (http://localhost:3000)
- Open the app in your browser

### 2. Manual Start

**Backend:**
```bash
cd pokemon_engines
pip install -r requirements.txt
python api_server.py
```

**Frontend (in another terminal):**
```bash
cd pokemon_engines/frontend
npm install
npm run dev
```

Then open http://localhost:3000 in your browser.

## 📖 Using the Frontend

### Dashboard
The homepage shows an overview of all three engines with quick access buttons.

### Team Engine (⚡ Team)
1. Select a **Region**: Hoenn, Sinnoh, or Galar
2. Choose a **Type Specialization**: Fire, Water, Grass, etc.
3. Set **Difficulty**: Easy, Normal, or Hard
4. Click **Generate Team** to create a new team

The generated team will display 6 Pokemon with their stats and types.

### Challenger Engine (⚡ Challenger)
1. First, generate a team using the **Team Engine**
2. Go to the **Challenger Engine** page
3. Select a **Strategy**:
   - **Aggressive**: Prioritizes offensive counters
   - **Balanced**: Mix of offense and defense
   - **Defensive**: Prioritizes defensive counters
4. Click **Select Challenger Team**

The selected team will show Pokemon that counter the Gym Leader team.

### Battle Prediction (⚡ Battle)
1. Generate both a **Gym Leader team** (Team Engine) and **Challenger team** (Challenger Engine)
2. Go to the **Battle Prediction** page
3. Click **Predict Battle** to analyze the matchup

Results show:
- **Predicted Winner** with confidence percentage
- **Team Strength** metrics for both teams
- **Pokemon Matchups** between the two teams

## 🎨 Frontend Architecture

### Component Structure
```
frontend/
├── components/          # Reusable UI components
│   ├── Navigation.tsx   # Top navigation bar
│   ├── PokemonCard.tsx  # Individual Pokemon card
│   ├── TeamDisplay.tsx  # Display full team
│   ├── LoadingSpinner.tsx
│   └── ErrorAlert.tsx
├── pages/              # Page-level components
│   ├── Dashboard.tsx
│   ├── TeamEngineView.tsx
│   ├── ChallengerEngineView.tsx
│   └── BattlePredictionView.tsx
├── services/           # API integration
│   └── api.ts          # Axios API client
├── stores/             # State management
│   └── appStore.ts     # Zustand global store
└── types/              # TypeScript types
    └── index.ts        # All type definitions
```

### State Management
The app uses **Zustand** for global state, storing:
- Current Gym Leader team
- Current Challenger team
- Last battle prediction
- System information (regions, specializations, strategies)
- Loading and error states

### API Integration
All API calls go through the `pokemonAPI` service which:
- Handles HTTP requests with Axios
- Manages CORS with the backend
- Provides typed responses
- Centralizes error handling

## 🎨 UI Components

### PokemonCard
Displays a single Pokemon with:
- Image (if available)
- Name and ID
- Type badges (color-coded)
- Base stats (HP, Attack, Defense)

### TeamDisplay
Shows a grid of 6 Pokemon with team-level info:
- Total Pokemon count
- Individual Pokemon cards
- Optional click handlers

### LoadingSpinner
Animated spinner with optional message, shown during API calls

### ErrorAlert
Red alert box for error messages with dismiss button

## 🛠️ Customization

### Styling
The app uses **Tailwind CSS** with custom Pokemon theme colors:
- Primary: `#FFC107` (Yellow)
- Secondary: `#3B4CCA` (Blue)
- Type colors defined for all 17 types

Modify `tailwind.config.js` to change colors.

### API Endpoint
By default, the frontend connects to `http://localhost:8000`.

To change this, set the environment variable:
```bash
REACT_APP_API_URL=http://your-api-server:8000
```

Or edit the API URL in `src/services/api.ts`:
```typescript
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
```

### Adding New Features
1. Create new components in `src/components/`
2. Create new pages in `src/pages/`
3. Add new types to `src/types/index.ts`
4. Add API methods to `src/services/api.ts`
5. Add routes to `src/App.tsx`

## 📦 Production Build

Build the frontend for production:
```bash
cd frontend
npm run build
```

This creates optimized files in `frontend/dist/`.

To preview the build locally:
```bash
npm run preview
```

Deploy the `dist/` folder to your web server (Vercel, Netlify, AWS S3, etc.)

## 🔧 Development Tips

### Hot Module Replacement (HMR)
The dev server automatically reloads when you save files. No need to refresh!

### Type Checking
Run TypeScript compiler without building:
```bash
npm run lint
```

### Browser DevTools
React Developer Tools extension recommended for debugging component state.

### Network Debugging
Open browser DevTools (F12) → Network tab to see API calls and responses.

## 🐛 Common Issues

### "Cannot reach backend API"
- Ensure backend is running on `http://localhost:8000`
- Check if port 8000 is blocked by firewall
- Verify `REACT_APP_API_URL` environment variable

### "Module not found" errors
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again
- Clear browser cache (Ctrl+Shift+Delete)

### "Port 3000 already in use"
- Frontend will automatically use next available port (3001, 3002, etc.)
- Or manually change port in `vite.config.ts`

### Slow performance
- Check Network tab in DevTools for slow API responses
- Verify backend is running efficiently
- Clear browser cache and node_modules

## 📚 Resources

- [React Documentation](https://react.dev)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)
- [Zustand GitHub](https://github.com/pmndrs/zustand)
- [Axios Documentation](https://axios-http.com/docs/intro)

## 🚀 Next Steps

1. **Customize Colors**: Edit `tailwind.config.js` to match your brand
2. **Add More Features**: Extend the components and pages
3. **Deploy Frontend**: Build and deploy to your hosting provider
4. **Deploy Backend**: Set up production API server
5. **Add Authentication**: Secure the API if needed

## 💡 Tips & Tricks

- **Dark Mode**: Already enabled! Light mode can be added to `tailwind.config.js`
- **Responsive Design**: Mobile-friendly by default with Tailwind's grid system
- **Icons**: Using Lucide React - add more icons from their library
- **Animations**: Custom Pokemon animations in `src/App.css`

---

**Questions?** Check the main [FRONTEND_README.md](./FRONTEND_README.md) for more details.

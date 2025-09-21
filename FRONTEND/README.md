# 🎨 PR Review Agent - Frontend Dashboard

A modern, responsive Next.js dashboard for visualizing PR review data from the PR Review Agent.

## ✨ Features

- **Interactive Dashboard**: Real-time overview of PR reviews with filtering and sorting
- **Detailed Review Pages**: In-depth view of individual PR analyses
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Modern UI**: Built with Tailwind CSS and DaisyUI components
- **Smooth Animations**: Engaging user experience with Framer Motion
- **Dark/Light Mode**: Automatic theme switching support

## 🛠️ Tech Stack

- **Framework**: Next.js 15.3.4 (App Router)
- **UI Library**: React 19
- **Styling**: Tailwind CSS 4 + DaisyUI 5
- **Icons**: Lucide React
- **Animations**: Framer Motion
- **Language**: JavaScript (JSX)

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. **Navigate to the frontend directory**:
```bash
cd FRONTEND
```

2. **Install dependencies**:
```bash
npm install
```

3. **Start the development server**:
```bash
npm run dev
```

4. **Open your browser**:
Navigate to [http://localhost:3000](http://localhost:3000)

## 📁 Project Structure

```
FRONTEND/
├── app/                          # Next.js App Router
│   ├── globals.css              # Global styles
│   ├── layout.jsx               # Root layout
│   ├── page.jsx                 # Dashboard homepage
│   ├── not-found.jsx            # 404 page
│   ├── error.jsx                # Error boundary
│   ├── analytics/               # Analytics pages
│   └── review/[id]/             # Dynamic review detail pages
├── components/                   # Reusable React components
│   ├── dashboard/               # Dashboard-specific components
│   ├── review/                  # Review detail components
│   ├── analytics/               # Analytics components
│   └── layout/                  # Layout components
├── hooks/                        # Custom React hooks
├── lib/                         # Utilities and data
├── jsconfig.json                # JavaScript configuration
├── next.config.mjs              # Next.js configuration
├── package.json                 # Dependencies
└── postcss.config.mjs           # PostCSS configuration
```

## 🔧 Configuration

### Path Aliases

The project uses path aliases for cleaner imports:

```javascript
// jsconfig.json
{
  "compilerOptions": {
    "paths": {
      "@/*": ["./*"],
      "@/components/*": ["./components/*"],
      "@/lib/*": ["./lib/*"],
      "@/hooks/*": ["./hooks/*"],
      "@/app/*": ["./app/*"]
    }
  }
}
```

### Example Usage

```javascript
// Instead of relative imports
import StatCard from '../../../components/dashboard/StatCard';
import { mockReviews } from '../../../lib/data';

// Use path aliases
import StatCard from '@/components/dashboard/StatCard';
import { mockReviews } from '@/lib/data';
```

## 📊 Dashboard Features

### Main Dashboard (`/`)

- **Overview Statistics**: Total reviews, average score, approval rate
- **Interactive Controls**: Search, filter by repository/status, sort options
- **Reviews Table**: Paginated list of all PR reviews
- **Real-time Updates**: Dynamic filtering and sorting

### Review Details (`/review/[id]`)

- **Score Visualization**: Large score display with color coding
- **Summary Card**: AI-generated review summary
- **Detailed Feedback**: Line-by-line comments and suggestions
- **Navigation**: Easy return to dashboard

### Analytics (`/analytics`)

- **Timeline Charts**: Review trends over time
- **Score Distribution**: Quality score distribution charts
- **Repository Insights**: Per-repository statistics

## 🎨 Styling & Theming

### DaisyUI Themes

The dashboard supports multiple themes through DaisyUI:

```css
/* Available themes */
- light (default)
- dark
- cupcake
- bumblebee
- emerald
- corporate
- synthwave
- retro
- cyberpunk
- valentine
- halloween
- garden
- forest
- aqua
- lofi
- pastel
- fantasy
- wireframe
- black
- luxury
- dracula
```

### Custom Animations

```css
/* Custom animation classes */
.animate-fade-in
.animate-fade-in-up
.animate-fade-in-down
.animate-fade-in-left
.animate-fade-in-right
```

## 📱 Responsive Design

The dashboard is fully responsive with breakpoints:

- **Mobile**: < 768px
- **Tablet**: 768px - 1024px
- **Desktop**: > 1024px

## 🔌 API Integration

Currently uses mock data from `lib/data.js`. To integrate with the backend:

1. **Replace mock data imports**:
```javascript
// Remove
import { mockReviews } from '@/lib/data';

// Add API calls
const fetchReviews = async () => {
  const response = await fetch('/api/reviews');
  return response.json();
};
```

2. **Update data fetching**:
```javascript
useEffect(() => {
  fetchReviews().then(setReviews);
}, []);
```

## 🧪 Available Scripts

```bash
# Development server
npm run dev

# Production build
npm run build

# Start production server
npm run start

# Lint code
npm run lint
```

## 🔍 Key Components

### Dashboard Components

- **`StatCard`**: Displays key metrics
- **`ReviewsTable`**: Interactive table of reviews
- **`DashboardControls`**: Search and filter controls
- **`DashboardSkeleton`**: Loading state

### Review Components

- **`ScoreCard`**: Visual score display
- **`SummaryCard`**: Review summary
- **`CommentCard`**: Individual feedback items

### Analytics Components

- **`ReviewsTimelineChart`**: Trend visualization
- **`ScoreDistributionChart`**: Score distribution

## 🚨 Fixed Issues

### ✅ Path Mapping Issue

**Problem**: Import error `Module not found: Can't resolve '@/lib/data'`

**Solution**: Updated `jsconfig.json` with correct path mappings:

```javascript
{
  "compilerOptions": {
    "paths": {
      "@/*": ["./*"],                    // Root directory access
      "@/components/*": ["./components/*"], // Components directory
      "@/lib/*": ["./lib/*"],              // Lib directory
      "@/hooks/*": ["./hooks/*"],          // Hooks directory
      "@/app/*": ["./app/*"]               // App directory
    }
  }
}
```

## 🔮 Future Enhancements

- [ ] Real-time WebSocket updates
- [ ] Advanced filtering options
- [ ] Export functionality (PDF, CSV)
- [ ] User authentication
- [ ] Team collaboration features
- [ ] Custom dashboard layouts
- [ ] Mobile app version
- [ ] Integration with CI/CD pipelines

## 🐛 Troubleshooting

### Common Issues

1. **Import Resolution Errors**:
   - Ensure `jsconfig.json` has correct paths
   - Restart the development server
   - Clear Next.js cache: `rm -rf .next`

2. **Styling Issues**:
   - Check Tailwind CSS configuration
   - Verify DaisyUI theme setup
   - Ensure PostCSS is configured correctly

3. **Build Errors**:
   - Update dependencies: `npm update`
   - Clear node_modules: `rm -rf node_modules && npm install`
   - Check for ESLint errors: `npm run lint`

## 📄 License

This project is part of the PR Review Agent suite and follows the same MIT license.

## 🤝 Contributing

1. Follow the existing code style
2. Use meaningful component names
3. Add proper TypeScript types (future)
4. Test on multiple screen sizes
5. Ensure accessibility compliance

---

**Happy coding!** 🎉
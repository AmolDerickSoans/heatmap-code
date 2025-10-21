# GazeMap Landing Page Plan

## Project Overview
Creating a modern, visually appealing SaaS landing page for GazeMap - an AI-powered predictive attention heatmap tool for UI/UX designers. The landing page will leverage Next.js 14 with App Router and Aceternity UI components to create a stunning, interactive experience.

## Technology Stack
- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Aceternity UI Components
- Framer Motion (for animations)
- NextAuth.js (for authentication)

## Design Principles
- Modern, clean aesthetic with dark theme as default
- Smooth animations and micro-interactions
- Focus on visual hierarchy and typography
- Mobile-first responsive design
- Fast loading times and performance optimization
- Accessibility compliance (WCAG 2.1 AA)

## Color Palette
- Primary: Deep Blue (#0F172A) - Dark background
- Secondary: Electric Blue (#3B82F6) - Accents and CTAs
- Accent: Teal (#06B6D4) - Highlights
- Text: White (#FFFFFF) - Primary text
- Text: Light Gray (#94A3B8) - Secondary text

## Typography
- Primary Font: Inter (modern, clean sans-serif)
- Font Weights: 300 (Light), 400 (Regular), 500 (Medium), 600 (Semi-bold), 700 (Bold)
- Heading Scale: 
  - H1: 48px (desktop) / 36px (mobile)
  - H2: 36px (desktop) / 28px (mobile)
  - H3: 24px (desktop) / 20px (mobile)
  - Body: 16px
  - Small: 14px

## Page Structure

### 1. Home Page
**Route:** `/`

#### Components:
1. **Navbar** - Fixed header with logo, navigation links, and CTA
2. **Hero Section** - Eye-catching headline, value proposition, and primary CTA
3. **Features Section** - Highlight key product features with icons
4. **How It Works** - Step-by-step process visualization
5. **Testimonials** - Customer reviews and success stories
6. **Pricing** - Tiered pricing options with feature comparison
7. **FAQ** - Accordion-style frequently asked questions
8. **CTA Section** - Final conversion-focused section
9. **Footer** - Comprehensive footer with links and legal

### 2. Dashboard Page
**Route:** `/dashboard`
- Protected route requiring authentication
- File upload area
- Heatmap visualization canvas
- Analysis results display
- Comparison tools

### 3. About Page
**Route:** `/about`
- Company mission and vision
- Team introduction
- Company timeline/history

### 4. Contact Page
**Route:** `/contact`
- Contact form
- Company information
- Map integration

### 5. Legal Pages
**Routes:** 
- `/terms` - Terms and Conditions
- `/privacy` - Privacy Policy
- `/refund` - Refund Policy

## Component Breakdown

### Navbar (`/components/Navbar.tsx`)
**Aceternity UI Components to Use:**
- Sticky Navbar with scroll effect
- Responsive hamburger menu for mobile

**Features:**
- Logo on left
- Navigation links (Product, Features, Pricing, About, Contact)
- Authentication buttons (Sign In/Sign Up)
- Dark mode toggle

### Hero Section (`/components/HeroSection.tsx`)
**Aceternity UI Components to Use:**
- Hero Highlight with text animation
- Background grid/dots effect
- 3D card effect for product visualization

**Features:**
- Compelling headline: "Predict User Attention Without Eye-Tracking Hardware"
- Subheading with value proposition
- Primary CTA button: "Start Free Trial"
- Secondary CTA: "Watch Demo"
- Hero image/animation showing heatmap visualization

### Features Section (`/components/FeaturesSection.tsx`)
**Aceternity UI Components to Use:**
- Feature sections with icons
- Bento grid for feature highlights
- Glare cards for interactive feature exploration

**Features:**
- 6 key features with icons:
  1. AI-Powered Predictions
  2. Real-time Analysis
  3. Figma Integration
  4. A/B Testing
  5. Element Scoring
  6. Export Options
- Brief descriptions and visual indicators

### How It Works (`/components/HowItWorks.tsx`)
**Aceternity UI Components to Use:**
- Step-by-step process visualization
- Animated timeline
- Direction aware 3D card effect

**Features:**
- 3-step process visualization:
  1. Upload Design
  2. AI Analysis
  3. Get Insights
- Icons and brief descriptions for each step
- Animated transitions between steps

### Testimonials (`/components/Testimonials.tsx`)
**Aceternity UI Components to Use:**
- Animated testimonials
- Infinite moving cards
- 3D card effect for testimonial display

**Features:**
- 5-6 customer testimonials with:
  - Customer photo
  - Quote
  - Name and title
  - Company logo
- Auto-rotation with pause on hover

### Pricing (`/components/PricingSection.tsx`)
**Aceternity UI Components to Use:**
- Pricing tables with toggle
- Animated tabs for monthly/annual billing
- Glare cards for plan highlighting

**Features:**
- 4 pricing tiers:
  1. Free (3 analyses/month)
  2. Starter ($39/month - 50 analyses)
  3. Pro ($99/month - 200 analyses)
  4. Team ($299/month - 1000 analyses)
- Feature comparison table
- Popular plan highlighting
- Annual discount toggle

### FAQ (`/components/FAQSection.tsx`)
**Aceternity UI Components to Use:**
- Accordion with smooth animations
- Expandable cards

**Features:**
- 8-10 common questions:
  - What is GazeMap?
  - How accurate are predictions?
  - What file formats are supported?
  - How long does analysis take?
  - Is there a free trial?
  - Can I cancel anytime?
  - Do you offer refunds?
  - How does Figma integration work?

### CTA Section (`/components/CTASection.tsx`)
**Aceternity UI Components to Use:**
- Gradient background sections
- Glare cards for CTA emphasis

**Features:**
- Strong headline: "Ready to Optimize Your Designs?"
- Subheading with urgency
- Primary CTA: "Start Free Trial"
- Secondary CTA: "Schedule Demo"

### Footer (`/components/Footer.tsx`)
**Aceternity UI Components to Use:**
- Comprehensive footer layouts
- Social media icons

**Features:**
- Company information
- Quick links to all pages
- Legal links (Terms, Privacy, Refund Policy)
- Social media links
- Newsletter signup
- Copyright information

### Terms and Conditions (`/app/terms/page.tsx`)
**Features:**
- Comprehensive terms and conditions
- Clear section organization
- Easy navigation

### Privacy Policy (`/app/privacy/page.tsx`)
**Features:**
- Detailed privacy policy
- Data collection explanation
- User rights information

### Refund Policy (`/app/refund/page.tsx`)
**Features:**
- Clear refund policy
- Conditions and timeframes
- Process explanation

## Animation and Interaction Plan

### Page Transitions
- Fade-in animations for all sections
- Staggered animations for feature lists
- Smooth scrolling navigation

### Micro-interactions
- Button hover effects
- Card hover animations
- Form input interactions
- Navigation link highlighting

### Performance Considerations
- Lazy loading for non-critical components
- Image optimization
- Code splitting
- Efficient animation implementation

## Responsive Design

### Breakpoints
- Mobile: 0px - 768px
- Tablet: 769px - 1024px
- Desktop: 1025px - 1200px
- Large Desktop: 1201px+

### Responsive Features
- Mobile-first approach
- Flexible grid layouts
- Appropriate font sizing
- Touch-friendly navigation
- Optimized images for each device

## Accessibility Features
- Semantic HTML structure
- ARIA labels for interactive elements
- Keyboard navigation support
- Sufficient color contrast
- Alt text for images
- Focus indicators

## SEO Optimization
- Meta tags for each page
- Structured data markup
- Fast loading times
- Mobile-friendly design
- Descriptive URLs
- XML sitemap

## Implementation Timeline

### Week 1: Setup and Core Components
- Project setup with Next.js and Aceternity UI
- Configure Tailwind CSS and dark mode
- Implement Navbar and Footer
- Create basic page structure

### Week 2: Hero and Features Sections
- Develop HeroSection with animations
- Build FeaturesSection with Aceternity components
- Implement HowItWorks section
- Add Testimonials component

### Week 3: Pricing and Legal Pages
- Create PricingSection with tiered plans
- Implement FAQSection with accordion
- Build CTASection
- Develop Terms, Privacy, and Refund pages

### Week 4: Polish and Optimization
- Implement animations and micro-interactions
- Optimize for performance
- Ensure responsive design
- Conduct accessibility audit
- Final testing and bug fixes

## Testing Plan
- Cross-browser compatibility testing
- Mobile responsiveness testing
- Performance testing (Lighthouse scores)
- Accessibility testing (axe, WAVE)
- User acceptance testing
- A/B testing for CTAs

## Deployment Considerations
- Vercel deployment optimization
- Domain configuration
- SSL certificate setup
- Analytics integration (Google Analytics, etc.)
- Error monitoring (Sentry, etc.)
- Performance monitoring

## Future Enhancements
- Blog section for content marketing
- Case studies and portfolio
- Integration with design tools (Figma plugin)
- API documentation
- Community features
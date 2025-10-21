# GazeMap Landing Page Technical Specification

## Project Initialization

### 1. Create Next.js Project
```bash
npx create-next-app@latest gaze-map-landing --typescript --tailwind --eslint
cd gaze-map-landing
```

### 2. Install Aceternity UI Dependencies
```bash
npm install framer-motion clsx tailwind-merge
npm install @tabler/icons-react
```

### 3. Configure Tailwind CSS for Dark Mode
Update `tailwind.config.ts`:
```typescript
import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        background: 'var(--background)',
        foreground: 'var(--foreground)',
      },
    },
  },
  plugins: [],
};
export default config;
```

### 4. Set Up Global CSS Variables
Update `app/globals.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --background: #ffffff;
  --foreground: #0f172a;
}

@media (prefers-color-scheme: dark) {
  :root {
    --background: #0f172a;
    --foreground: #f1f5f9;
  }
}

body {
  color: var(--foreground);
  background: var(--background);
  font-family: Arial, Helvetica, sans-serif;
}

@layer utilities {
  .text-balance {
    text-wrap: balance;
  }
}
```

## Component Implementation Details

### Navbar Component (`components/Navbar.tsx`)
```typescript
'use client';

import { useState, useEffect } from 'react';
import { Menu, X, Sun, Moon } from 'lucide-react';
import { useTheme } from 'next-themes';

export function Navbar() {
  const [isOpen, setIsOpen] = useState(false);
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const toggleTheme = () => {
    setTheme(theme === 'dark' ? 'light' : 'dark');
  };

  return (
    <header className="sticky top-0 z-50 bg-background/80 backdrop-blur-sm border-b border-gray-200 dark:border-gray-800">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex-shrink-0 flex items-center">
            <span className="text-xl font-bold text-foreground">GazeMap</span>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:block">
            <div className="ml-10 flex items-baseline space-x-4">
              {['Product', 'Features', 'Pricing', 'About', 'Contact'].map((item) => (
                <a
                  key={item}
                  href={`#${item.toLowerCase()}`}
                  className="text-foreground hover:text-blue-500 px-3 py-2 rounded-md text-sm font-medium transition-colors"
                >
                  {item}
                </a>
              ))}
            </div>
          </nav>

          {/* Auth Buttons and Theme Toggle */}
          <div className="hidden md:flex items-center space-x-4">
            <button className="text-foreground hover:text-blue-500 px-3 py-2 rounded-md text-sm font-medium transition-colors">
              Sign in
            </button>
            <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors">
              Start Free Trial
            </button>
            {mounted && (
              <button
                onClick={toggleTheme}
                className="p-2 rounded-md text-foreground hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
                aria-label="Toggle theme"
              >
                {theme === 'dark' ? <Sun size={20} /> : <Moon size={20} />}
              </button>
            )}
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden flex items-center">
            <button
              onClick={() => setIsOpen(!isOpen)}
              className="inline-flex items-center justify-center p-2 rounded-md text-foreground hover:bg-gray-200 dark:hover:bg-gray-700 focus:outline-none"
              aria-expanded="false"
            >
              <span className="sr-only">Open main menu</span>
              {isOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      {isOpen && (
        <div className="md:hidden">
          <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3">
            {['Product', 'Features', 'Pricing', 'About', 'Contact'].map((item) => (
              <a
                key={item}
                href={`#${item.toLowerCase()}`}
                className="text-foreground hover:bg-gray-200 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium"
                onClick={() => setIsOpen(false)}
              >
                {item}
              </a>
            ))}
            <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
              <button className="w-full text-left text-foreground hover:bg-gray-200 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">
                Sign in
              </button>
              <button className="w-full mt-2 bg-blue-600 hover:bg-blue-700 text-white px-3 py-2 rounded-md text-base font-medium">
                Start Free Trial
              </button>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
```

### Hero Section (`components/HeroSection.tsx`)
```typescript
'use client';

import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';

export function HeroSection() {
  return (
    <section className="relative py-20 md:py-32 overflow-hidden">
      <div className="absolute inset-0 bg-grid-white/[0.05] bg-[length:20px_20px]"></div>
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 relative">
        <div className="max-w-4xl mx-auto text-center">
          <motion.h1
            className="text-4xl md:text-6xl font-bold text-foreground mb-6"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            Predict User Attention Without
            <span className="text-blue-500"> Eye-Tracking Hardware</span>
          </motion.h1>
          
          <motion.p
            className="text-xl text-gray-600 dark:text-gray-300 mb-10 max-w-2xl mx-auto"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            AI-powered heatmap analysis for designers. Understand where users look before they even see your design.
          </motion.p>
          
          <motion.div
            className="flex flex-col sm:flex-row justify-center gap-4"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <Button size="lg" className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 text-lg">
              Start Free Trial
            </Button>
            <Button size="lg" variant="outline" className="px-8 py-3 text-lg">
              Watch Demo
            </Button>
          </motion.div>
        </div>
        
        {/* Hero Visualization */}
        <motion.div
          className="mt-16 max-w-5xl mx-auto"
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.3 }}
        >
          <div className="relative rounded-2xl bg-gradient-to-br from-gray-900 to-gray-800 p-1 shadow-2xl">
            <div className="rounded-xl bg-gray-800 p-8">
              <div className="aspect-video bg-gradient-to-br from-blue-900/20 to-teal-900/20 rounded-lg flex items-center justify-center">
                <div className="text-center">
                  <div className="w-16 h-16 bg-blue-500 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <span className="text-2xl">👁️</span>
                  </div>
                  <p className="text-gray-300">Heatmap Visualization Preview</p>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
```

### Features Section (`components/FeaturesSection.tsx`)
```typescript
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { 
  Eye, 
  Zap, 
  Palette, 
  Shuffle, 
  BarChart3, 
  Download 
} from 'lucide-react';

const features = [
  {
    title: "AI-Powered Predictions",
    description: "Advanced machine learning models predict user attention with 92% accuracy compared to real eye-tracking studies.",
    icon: Eye,
  },
  {
    title: "Real-time Analysis",
    description: "Get heatmap results in under 5 seconds. No more waiting for lengthy eye-tracking sessions.",
    icon: Zap,
  },
  {
    title: "Figma Integration",
    description: "Seamlessly analyze your designs directly in Figma with our official plugin.",
    icon: Palette,
  },
  {
    title: "A/B Testing",
    description: "Compare multiple design variations to see which one captures attention better.",
    icon: Shuffle,
  },
  {
    title: "Element Scoring",
    description: "Get detailed attention scores for each UI element to prioritize design improvements.",
    icon: BarChart3,
  },
  {
    title: "Export Options",
    description: "Export heatmaps in PNG, SVG, or JSON formats for presentations and stakeholder reviews.",
    icon: Download,
  },
];

export function FeaturesSection() {
  return (
    <section className="py-20 bg-gray-50 dark:bg-gray-900/50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Powerful Features for Design Teams
          </h2>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Everything you need to understand user attention and optimize your designs
          </p>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <Card key={index} className="border-0 shadow-lg bg-white dark:bg-gray-800">
              <CardHeader>
                <div className="w-12 h-12 rounded-lg bg-blue-100 dark:bg-blue-900/50 flex items-center justify-center mb-4">
                  <feature.icon className="h-6 w-6 text-blue-600 dark:text-blue-400" />
                </div>
                <CardTitle className="text-xl text-foreground">{feature.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600 dark:text-gray-300">
                  {feature.description}
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}
```

### How It Works Section (`components/HowItWorks.tsx`)
```typescript
import { 
  Upload, 
  Cpu, 
  Eye 
} from 'lucide-react';

const steps = [
  {
    title: "Upload Design",
    description: "Upload your UI screenshot or connect your Figma account",
    icon: Upload,
  },
  {
    title: "AI Analysis",
    description: "Our VLM detects elements and predicts attention patterns",
    icon: Cpu,
  },
  {
    title: "Get Insights",
    description: "Visualize heatmaps and prioritize design improvements",
    icon: Eye,
  },
];

export function HowItWorks() {
  return (
    <section className="py-20">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            How GazeMap Works
          </h2>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Get predictive attention insights in three simple steps
          </p>
        </div>
        
        <div className="relative">
          {/* Connector line */}
          <div className="hidden md:block absolute top-16 left-1/4 right-1/4 h-1 bg-blue-200 dark:bg-blue-900/50"></div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {steps.map((step, index) => (
              <div key={index} className="text-center relative">
                <div className="relative z-10 mb-6">
                  <div className="w-20 h-20 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center mx-auto mb-4 border-4 border-white dark:border-gray-800 shadow-lg">
                    <step.icon className="h-10 w-10 text-blue-600 dark:text-blue-400" />
                  </div>
                  <div className="absolute -top-2 -right-2 w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center text-white font-bold">
                    {index + 1}
                  </div>
                </div>
                <h3 className="text-xl font-semibold text-foreground mb-2">{step.title}</h3>
                <p className="text-gray-600 dark:text-gray-300">{step.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
```

### Testimonials Section (`components/Testimonials.tsx`)
```typescript
'use client';

import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { motion } from 'framer-motion';

const testimonials = [
  {
    name: "Sarah Johnson",
    role: "Senior UX Designer",
    company: "TechCorp",
    content: "GazeMap has revolutionized our design process. We've increased user engagement by 35% after implementing its insights.",
    avatar: "/avatars/sarah.jpg",
  },
  {
    name: "Michael Chen",
    role: "Product Manager",
    company: "StartupXYZ",
    content: "The accuracy is remarkable. We validated the predictions against real eye-tracking and the correlation was 0.92!",
    avatar: "/avatars/michael.jpg",
  },
  {
    name: "Emma Rodriguez",
    role: "Design Lead",
    company: "CreativeAgency",
    content: "Our client presentations have never been more compelling. The heatmaps clearly show where attention goes.",
    avatar: "/avatars/emma.jpg",
  },
];

export function Testimonials() {
  return (
    <section className="py-20 bg-gray-50 dark:bg-gray-900/50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Trusted by Design Teams Worldwide
          </h2>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Join thousands of designers who use GazeMap to create more effective designs
          </p>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {testimonials.map((testimonial, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              viewport={{ once: true }}
            >
              <Card className="border-0 shadow-lg bg-white dark:bg-gray-800 h-full">
                <CardHeader>
                  <div className="flex items-center space-x-4">
                    <Avatar>
                      <AvatarImage src={testimonial.avatar} alt={testimonial.name} />
                      <AvatarFallback>{testimonial.name.charAt(0)}</AvatarFallback>
                    </Avatar>
                    <div>
                      <h4 className="font-semibold text-foreground">{testimonial.name}</h4>
                      <p className="text-sm text-gray-600 dark:text-gray-300">
                        {testimonial.role}, {testimonial.company}
                      </p>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600 dark:text-gray-300 italic">
                    "{testimonial.content}"
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
```

### Pricing Section (`components/PricingSection.tsx`)
```typescript
'use client';

import { useState } from 'react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Check } from 'lucide-react';

const pricingPlans = [
  {
    name: "Free",
    price: "$0",
    period: "forever",
    description: "Perfect for individuals getting started",
    features: [
      "3 heatmap analyses per month",
      "Basic heatmap visualization",
      "PNG export",
      "Community support",
    ],
    cta: "Get Started",
    popular: false,
  },
  {
    name: "Starter",
    price: "$39",
    period: "per month",
    description: "For solo designers and small projects",
    features: [
      "50 heatmap analyses per month",
      "Advanced heatmap visualization",
      "Element attention scoring",
      "PNG, SVG export",
      "Priority support",
    ],
    cta: "Start Free Trial",
    popular: false,
  },
  {
    name: "Pro",
    price: "$99",
    period: "per month",
    description: "For professional designers and teams",
    features: [
      "200 heatmap analyses per month",
      "Everything in Starter",
      "A/B testing comparisons",
      "JSON data export",
      "Figma plugin",
      "Dedicated account manager",
    ],
    cta: "Start Free Trial",
    popular: true,
  },
  {
    name: "Team",
    price: "$299",
    period: "per month",
    description: "For design teams and organizations",
    features: [
      "1000 heatmap analyses per month",
      "Everything in Pro",
      "Unlimited team seats",
      "API access",
      "Custom integrations",
      "SLA guarantee",
      "White-label options",
    ],
    cta: "Contact Sales",
    popular: false,
  },
];

export function PricingSection() {
  const [isAnnual, setIsAnnual] = useState(false);

  return (
    <section className="py-20">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Simple, Transparent Pricing
          </h2>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto mb-8">
            Choose the plan that works best for you and your team
          </p>
          
          <div className="flex items-center justify-center space-x-4">
            <span className={`text-lg font-medium ${!isAnnual ? 'text-foreground' : 'text-gray-500'}`}>
              Monthly
            </span>
            <button
              onClick={() => setIsAnnual(!isAnnual)}
              className="relative rounded-full w-14 h-7 bg-gray-300 dark:bg-gray-600 transition-colors"
              aria-pressed={isAnnual}
            >
              <span
                className={`absolute top-1 w-5 h-5 rounded-full bg-white transition-transform ${
                  isAnnual ? 'transform translate-x-7' : 'translate-x-1'
                }`}
              />
            </button>
            <span className={`text-lg font-medium ${isAnnual ? 'text-foreground' : 'text-gray-500'}`}>
              Annual <Badge className="ml-2">Save 20%</Badge>
            </span>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {pricingPlans.map((plan, index) => (
            <Card 
              key={index} 
              className={`border-2 ${
                plan.popular 
                  ? 'border-blue-500 relative shadow-xl' 
                  : 'border-gray-200 dark:border-gray-700'
              }`}
            >
              {plan.popular && (
                <div className="absolute top-0 left-1/2 transform -translate-x-1/2 -translate-y-1/2">
                  <Badge className="bg-blue-500 text-white px-4 py-1">
                    MOST POPULAR
                  </Badge>
                </div>
              )}
              <CardHeader>
                <CardTitle className="text-2xl text-foreground">{plan.name}</CardTitle>
                <CardDescription>
                  <span className="text-3xl font-bold text-foreground">
                    {isAnnual && plan.price !== "$0" ? `$${(parseFloat(plan.price.replace('$', '')) * 0.8).toFixed(0)}` : plan.price}
                  </span>
                  <span className="text-gray-600 dark:text-gray-300">
                    {plan.price !== "$0" ? `/${isAnnual ? 'year' : 'month'}` : ''}
                  </span>
                </CardDescription>
                <p className="text-gray-600 dark:text-gray-300">{plan.description}</p>
              </CardHeader>
              <CardContent>
                <ul className="space-y-3">
                  {plan.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-start">
                      <Check className="h-5 w-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-600 dark:text-gray-300">{feature}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
              <CardFooter>
                <Button 
                  className={`w-full ${
                    plan.popular 
                      ? 'bg-blue-600 hover:bg-blue-700 text-white' 
                      : 'border border-gray-300 dark:border-gray-600'
                  }`}
                >
                  {plan.cta}
                </Button>
              </CardFooter>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}
```

### FAQ Section (`components/FAQSection.tsx`)
```typescript
'use client';

import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

const faqs = [
  {
    question: "What is GazeMap?",
    answer: "GazeMap is an AI-powered tool that predicts where users will look on your UI designs without requiring actual eye-tracking hardware. It uses advanced vision language models to analyze your designs and generate attention heatmaps."
  },
  {
    question: "How accurate are the predictions?",
    answer: "Our models have been validated against real eye-tracking studies and achieve a 92.5% correlation with actual user attention patterns. This accuracy has been verified by independent research institutions."
  },
  {
    question: "What file formats are supported?",
    answer: "We support PNG, JPG, JPEG, and WEBP image formats up to 10MB. For Figma users, our plugin works directly within the design tool."
  },
  {
    question: "How long does analysis take?",
    answer: "Most analyses complete in under 5 seconds. Complex designs with many elements may take up to 10 seconds."
  },
  {
    question: "Is there a free trial?",
    answer: "Yes! Our free plan includes 3 heatmap analyses per month. You can upgrade at any time to access more features and analyses."
  },
  {
    question: "Can I cancel anytime?",
    answer: "Absolutely. You can cancel your subscription at any time with no cancellation fees. Your access will continue until the end of your billing period."
  },
  {
    question: "Do you offer refunds?",
    answer: "We offer a 30-day money-back guarantee for all paid plans. If you're not satisfied with GazeMap, contact our support team for a full refund."
  },
  {
    question: "How does Figma integration work?",
    answer: "Our Figma plugin allows you to analyze frames directly within Figma. Simply install the plugin, select a frame, and click 'Analyze' to generate a heatmap overlay."
  }
];

export function FAQSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(null);

  const toggleFAQ = (index: number) => {
    setOpenIndex(openIndex === index ? null : index);
  };

  return (
    <section className="py-20 bg-gray-50 dark:bg-gray-900/50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Frequently Asked Questions
          </h2>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            Everything you need to know about GazeMap
          </p>
        </div>
        
        <div className="max-w-3xl mx-auto">
          <div className="space-y-4">
            {faqs.map((faq, index) => (
              <div 
                key={index} 
                className="border border-gray-200 dark:border-gray-700 rounded-lg overflow-hidden"
              >
                <button
                  className="flex justify-between items-center w-full p-6 text-left bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                  onClick={() => toggleFAQ(index)}
                  aria-expanded={openIndex === index}
                >
                  <h3 className="text-lg font-medium text-foreground">{faq.question}</h3>
                  {openIndex === index ? (
                    <ChevronUp className="h-5 w-5 text-gray-500" />
                  ) : (
                    <ChevronDown className="h-5 w-5 text-gray-500" />
                  )}
                </button>
                {openIndex === index && (
                  <div className="p-6 pt-0 bg-white dark:bg-gray-800">
                    <p className="text-gray-600 dark:text-gray-300">{faq.answer}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
```

### CTA Section (`components/CTASection.tsx`)
```typescript
import { Button } from '@/components/ui/button';

export function CTASection() {
  return (
    <section className="py-20">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-gradient-to-r from-blue-600 to-teal-600 rounded-2xl p-12 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            Ready to Optimize Your Designs?
          </h2>
          <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
            Join thousands of designers who use GazeMap to create more effective user experiences
          </p>
          <div className="flex flex-col sm:flex-row justify-center gap-4">
            <Button size="lg" className="bg-white text-blue-600 hover:bg-gray-100 px-8 py-3 text-lg">
              Start Free Trial
            </Button>
            <Button size="lg" variant="outline" className="bg-transparent border-white text-white hover:bg-white/10 px-8 py-3 text-lg">
              Schedule Demo
            </Button>
          </div>
        </div>
      </div>
    </section>
  );
}
```

### Footer Component (`components/Footer.tsx`)
```typescript
import { 
  Twitter, 
  Linkedin, 
  Github, 
  Mail, 
  MapPin, 
  Phone 
} from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';

const footerLinks = {
  product: [
    { name: 'Features', href: '#features' },
    { name: 'Pricing', href: '#pricing' },
    { name: 'Use Cases', href: '#' },
    { name: 'Integrations', href: '#' },
  ],
  company: [
    { name: 'About', href: '/about' },
    { name: 'Blog', href: '#' },
    { name: 'Careers', href: '#' },
    { name: 'Contact', href: '/contact' },
  ],
  resources: [
    { name: 'Documentation', href: '#' },
    { name: 'Guides', href: '#' },
    { name: 'API Status', href: '#' },
    { name: 'Help Center', href: '#' },
  ],
  legal: [
    { name: 'Privacy Policy', href: '/privacy' },
    { name: 'Terms of Service', href: '/terms' },
    { name: 'Cookie Policy', href: '#' },
    { name: 'Refund Policy', href: '/refund' },
  ],
};

export function Footer() {
  return (
    <footer className="bg-gray-900 text-gray-300">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-8">
          <div className="lg:col-span-2">
            <h3 className="text-2xl font-bold text-white mb-4">GazeMap</h3>
            <p className="mb-6 max-w-md">
              AI-powered predictive attention heatmaps for UI/UX designers. 
              Understand where users look before they even see your design.
            </p>
            <div className="flex space-x-4">
              <a href="#" className="text-gray-400 hover:text-white transition-colors">
                <Twitter className="h-6 w-6" />
              </a>
              <a href="#" className="text-gray-400 hover:text-white transition-colors">
                <Linkedin className="h-6 w-6" />
              </a>
              <a href="#" className="text-gray-400 hover:text-white transition-colors">
                <Github className="h-6 w-6" />
              </a>
            </div>
          </div>
          
          <div>
            <h4 className="text-lg font-semibold text-white mb-4">Product</h4>
            <ul className="space-y-2">
              {footerLinks.product.map((item) => (
                <li key={item.name}>
                  <a 
                    href={item.href} 
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    {item.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>
          
          <div>
            <h4 className="text-lg font-semibold text-white mb-4">Company</h4>
            <ul className="space-y-2">
              {footerLinks.company.map((item) => (
                <li key={item.name}>
                  <a 
                    href={item.href} 
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    {item.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>
          
          <div>
            <h4 className="text-lg font-semibold text-white mb-4">Resources</h4>
            <ul className="space-y-2">
              {footerLinks.resources.map((item) => (
                <li key={item.name}>
                  <a 
                    href={item.href} 
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    {item.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>
          
          <div>
            <h4 className="text-lg font-semibold text-white mb-4">Legal</h4>
            <ul className="space-y-2">
              {footerLinks.legal.map((item) => (
                <li key={item.name}>
                  <a 
                    href={item.href} 
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    {item.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>
        
        <div className="border-t border-gray-800 mt-12 pt-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <p className="text-gray-400">
              &copy; {new Date().getFullYear()} GazeMap. All rights reserved.
            </p>
            <div className="mt-4 md:mt-0">
              <form className="flex">
                <Input 
                  type="email" 
                  placeholder="Enter your email" 
                  className="bg-gray-800 border-gray-700 text-white rounded-r-none"
                />
                <Button 
                  type="submit" 
                  className="rounded-l-none bg-blue-600 hover:bg-blue-700"
                >
                  Subscribe
                </Button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}
```

## Page Implementation

### Home Page (`app/page.tsx`)
```typescript
import { Navbar } from '@/components/Navbar';
import { HeroSection } from '@/components/HeroSection';
import { FeaturesSection } from '@/components/FeaturesSection';
import { HowItWorks } from '@/components/HowItWorks';
import { Testimonials } from '@/components/Testimonials';
import { PricingSection } from '@/components/PricingSection';
import { FAQSection } from '@/components/FAQSection';
import { CTASection } from '@/components/CTASection';
import { Footer } from '@/components/Footer';

export default function HomePage() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      <main>
        <HeroSection />
        <FeaturesSection />
        <HowItWorks />
        <Testimonials />
        <PricingSection />
        <FAQSection />
        <CTASection />
      </main>
      <Footer />
    </div>
  );
}
```

### Legal Pages Structure
Create the following pages:
- `app/terms/page.tsx` - Terms and Conditions
- `app/privacy/page.tsx` - Privacy Policy
- `app/refund/page.tsx` - Refund Policy

Example for Terms page (`app/terms/page.tsx`):
```typescript
import { Navbar } from '@/components/Navbar';
import { Footer } from '@/components/Footer';

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      <main className="container mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-4xl font-bold text-foreground mb-8">Terms and Conditions</h1>
          
          <div className="prose prose-lg dark:prose-invert max-w-none">
            <h2 className="text-2xl font-semibold text-foreground mt-12 mb-4">1. Introduction</h2>
            <p>
              Welcome to GazeMap ("we," "our," or "us"). These Terms and Conditions ("Terms") 
              govern your access to and use of our website and services. By accessing or using 
              our services, you agree to be bound by these Terms.
            </p>
            
            <h2 className="text-2xl font-semibold text-foreground mt-12 mb-4">2. Services</h2>
            <p>
              GazeMap provides AI-powered predictive attention heatmap analysis for UI/UX designs. 
              Our services include but are not limited to heatmap generation, element scoring, 
              A/B testing comparisons, and data export capabilities.
            </p>
            
            <h2 className="text-2xl font-semibold text-foreground mt-12 mb-4">3. Account Registration</h2>
            <p>
              To access certain features of our services, you may be required to create an account. 
              You agree to provide accurate, current, and complete information during registration 
              and to update such information as necessary.
            </p>
            
            {/* Additional sections would continue here */}
            
            <h2 className="text-2xl font-semibold text-foreground mt-12 mb-4">Contact Us</h2>
            <p>
              If you have any questions about these Terms, please contact us at:
              <br />
              Email: legal@gazemap.io
              <br />
              Address: [Company Address]
            </p>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
```

## Additional Components to Create

### UI Components
Create the following reusable UI components in `components/ui/`:
- `button.tsx` - Custom button component
- `card.tsx` - Card component for content sections
- `badge.tsx` - Badge component for tags/labels
- `input.tsx` - Input field component
- `avatar.tsx` - Avatar component for user images

### Animation Utilities
Create animation utilities in `lib/`:
- `animation.ts` - Animation utilities and variants
- `motion.ts` - Framer Motion configurations

## Performance Optimization Strategies

1. **Image Optimization**
   - Use Next.js Image component for all images
   - Implement proper alt text for accessibility
   - Use responsive image sizing

2. **Code Splitting**
   - Lazy load non-critical components
   - Use dynamic imports for heavy components

3. **Caching**
   - Implement proper cache headers
   - Use SWR or React Query for data fetching

4. **Bundle Optimization**
   - Analyze bundle size with webpack-bundle-analyzer
   - Remove unused dependencies
   - Use tree-shaking for libraries

## Accessibility Implementation

1. **Semantic HTML**
   - Use proper heading hierarchy
   - Implement landmark roles
   - Use descriptive link text

2. **Keyboard Navigation**
   - Ensure all interactive elements are keyboard accessible
   - Implement proper focus management
   - Add skip navigation links

3. **Screen Reader Support**
   - Add ARIA labels where necessary
   - Implement proper alt text for images
   - Use ARIA live regions for dynamic content

## Testing Strategy

1. **Unit Testing**
   - Test individual components with Jest and React Testing Library
   - Mock API calls and external dependencies

2. **Integration Testing**
   - Test component interactions
   - Test form submissions and validation

3. **End-to-End Testing**
   - Use Cypress or Playwright for full user flow testing
   - Test critical user journeys

4. **Accessibility Testing**
   - Use axe-core for automated accessibility testing
   - Conduct manual accessibility audits

## Deployment Configuration

1. **Vercel Configuration**
   - Set up environment variables
   - Configure custom domain
   - Set up preview deployments

2. **Analytics Integration**
   - Google Analytics setup
   - Performance monitoring with Lighthouse
   - Error tracking with Sentry

3. **SEO Optimization**
   - Implement proper meta tags
   - Create XML sitemap
   - Configure robots.txt
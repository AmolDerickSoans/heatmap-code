'use client';

import { motion } from 'framer-motion';
import { Tabs } from '@/components/ui/tabs';
import { FeatureCard } from '@/components/aceternity/FeatureCard';
import { Eye, Zap, BarChart3, Users, Palette, Brain, Cpu, Layers } from 'lucide-react';

export function FeaturesSection() {
  const features = [
    {
      title: "Heatmaps & Focus Maps",
      description: "Detailed visualizations showing where users will look within the first 3-5 seconds",
      icon: <Eye className="h-6 w-6" />,
    },
    {
      title: "Automatic AOI Detection",
      description: "Intelligent identification of key areas like CTAs, headlines, and images",
      icon: <Cpu className="h-6 w-6" />,
    },
    {
      title: "Attention Percentages",
      description: "Precise metrics for attention distribution per design element",
      icon: <BarChart3 className="h-6 w-6" />,
    },
    {
      title: "Design Comparison Tool",
      description: "Side-by-side analysis to validate improvements between versions",
      icon: <Layers className="h-6 w-6" />,
    },
    {
      title: "API & Plugin Integration",
      description: "Seamless integration into your existing design and development workflows",
      icon: <Palette className="h-6 w-6" />,
    },
    {
      title: "Multi-Channel Insights",
      description: "Analysis across web, mobile, and advertising formats",
      icon: <Brain className="h-6 w-6" />,
    },
  ];

  const tabs = [
    {
      title: "Core Features",
      value: "core",
      content: (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-8">
          {features.slice(0, 3).map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
            >
              <FeatureCard
                title={feature.title}
                description={feature.description}
                icon={feature.icon}
              />
            </motion.div>
          ))}
        </div>
      ),
    },
    {
      title: "Advanced Tools",
      value: "advanced",
      content: (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-8">
          {features.slice(3).map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
            >
              <FeatureCard
                title={feature.title}
                description={feature.description}
                icon={feature.icon}
              />
            </motion.div>
          ))}
        </div>
      ),
    },
  ];

  return (
    <section className="py-20 bg-gray-50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl mx-auto text-center mb-16">
          <motion.h2
            className="text-3xl md:text-4xl font-bold text-foreground mb-4"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            viewport={{ once: true }}
          >
            What We Do
          </motion.h2>
          <motion.p
            className="text-xl text-gray-600 mb-6"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            viewport={{ once: true }}
          >
            We use custom AI models trained on millions of human fixations and gaze points to predict where users will look—within the first 3-5 seconds—on your designs, ads, or webpages.
          </motion.p>
          <motion.div 
            className="bg-blue-50 p-4 rounded-lg text-left max-w-2xl mx-auto"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            viewport={{ once: true }}
          >
            <ul className="list-disc pl-5 space-y-2 text-gray-700">
              <li>No participants. No lab. All results are delivered in seconds.</li>
              <li>Trained on 30+ million gaze points from multiple eye tracking studies.</li>
              <li>Validated with real human behavior (clicks/conversions) and benchmark datasets.</li>
            </ul>
          </motion.div>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          viewport={{ once: true }}
        >
          <Tabs tabs={tabs} contentClassName="mt-8" />
        </motion.div>
      </div>
    </section>
  );
}
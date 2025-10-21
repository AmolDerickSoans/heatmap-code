'use client';

import { motion } from 'framer-motion';
import { Quote, TrendingUp, MousePointer, BarChart } from 'lucide-react';

const testimonials = [
  {
    name: "Sarah Johnson",
    role: "Lead UX Designer",
    company: "E-commerce Platform",
    content: "After incorporating GazeMap's attention percentage metrics and AOI-based redesigns, we saw a 17% reduction in bounce rate and 15% higher conversion rates vs our control versions.",
    metric: "17% Lower Bounce Rate",
    icon: TrendingUp,
  },
  {
    name: "Michael Chen",
    role: "Marketing Director",
    company: "Digital Agency",
    content: "Changing our ad layout per GazeMap's heatmap led to 12% more clicks and 8% better engagement vs our prior best-performing ad. The accuracy is remarkable at 95-98%.",
    metric: "12% More Clicks",
    icon: MousePointer,
  },
  {
    name: "Emma Rodriguez",
    role: "Product Manager",
    company: "SaaS Startup",
    content: "Our clarity score correlated with reduced bounce rate by 17% on average across clients. The automatic AOI detection saves us hours of manual analysis.",
    metric: "17% Bounce Rate Reduction",
    icon: BarChart,
  },
];

export function Testimonials() {
  return (
    <section className="py-20 bg-gray-50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Real Results from Real Teams
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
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
              className="border-0 shadow-lg bg-white rounded-lg p-6 h-full border border-gray-100"
            >
              <div className="text-blue-500 mb-4">
                <Quote className="h-8 w-8" />
              </div>
              <p className="text-gray-600 italic mb-6">
                &ldquo;{testimonial.content}&rdquo;
              </p>
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className="bg-gray-200 border-2 border-dashed rounded-xl w-16 h-16" />
                  <div className="ml-4">
                    <h4 className="font-semibold text-foreground">{testimonial.name}</h4>
                    <p className="text-sm text-gray-600">
                      {testimonial.role}, {testimonial.company}
                    </p>
                  </div>
                </div>
                <div className="bg-blue-100 p-3 rounded-full">
                  <testimonial.icon className="h-6 w-6 text-blue-600" />
                </div>
              </div>
              <div className="mt-4">
                <span className="inline-block bg-blue-500 text-white text-sm font-bold px-3 py-1 rounded-full">
                  {testimonial.metric}
                </span>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
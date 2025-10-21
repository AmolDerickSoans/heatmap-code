'use client';

import { motion } from 'framer-motion';
import { TextGenerateEffect } from '@/components/ui/text-generate-effect';
import Link from 'next/link';

export function HeroSection() {
  return (
    <section className="relative py-20 md:py-32 overflow-hidden">
      <div className="absolute inset-0 bg-grid-pattern"></div>
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 relative">
        <div className="max-w-4xl mx-auto text-center">
          <motion.h1
            className="text-4xl md:text-5xl font-bold text-foreground mb-6"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            See What Users &apos;See&apos;—Before They Even Move a Mouse
          </motion.h1>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            <TextGenerateEffect 
              words="Predictive AI-Powered Visual Attention Analytics with 95-98% accuracy, faster, cheaper, and more insightful than traditional eye tracking."
              className="text-xl text-gray-600 mb-10 max-w-3xl mx-auto"
            />
          </motion.div>
          
           <motion.div
             className="flex flex-col sm:flex-row justify-center gap-4"
             initial={{ opacity: 0, y: 20 }}
             animate={{ opacity: 1, y: 0 }}
             transition={{ duration: 0.5, delay: 0.2 }}
           >
              <Link href="/dashboard" className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-md text-lg font-medium transition-colors inline-block text-center">
                Get Started
              </Link>
             <button className="bg-transparent border border-gray-300 text-foreground hover:bg-gray-100 px-8 py-3 rounded-md text-lg font-medium transition-colors">
               Watch Demo
             </button>
           </motion.div>
        </div>
        
        {/* Hero Visualization */}
        <motion.div
          className="mt-16 max-w-5xl mx-auto"
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.3 }}
        >
          <div className="relative rounded-2xl bg-gradient-border shadow-xl">
            <div className="rounded-xl bg-white p-8">
              <div className="aspect-video bg-gradient-to-br from-blue-50 to-teal-50 rounded-lg flex items-center justify-center">
                <div className="text-center">
                  <div className="w-16 h-16 bg-blue-500 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <span className="text-2xl text-white">👁️</span>
                  </div>
                  <p className="text-gray-600">Heatmap Visualization Preview</p>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
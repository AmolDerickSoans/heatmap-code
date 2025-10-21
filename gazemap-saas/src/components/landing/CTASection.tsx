'use client'

import Link from 'next/link'

export function CTASection() {
  return (
    <section className="py-20">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-gradient-to-r from-blue-600 to-teal-600 rounded-2xl p-12 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            See How Your Design Performs in Under 60 Seconds
          </h2>
          <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
            Try our predictive heatmap tool for free today—see how your design performs before users even see it
          </p>
           <div className="flex flex-col sm:flex-row justify-center gap-4">
              <Link href="/dashboard" className="bg-white text-blue-600 hover:bg-gray-100 px-8 py-3 rounded-md text-lg font-medium transition-colors inline-block text-center">
                Get Started
              </Link>
             <button className="bg-transparent border border-white text-white hover:bg-white/10 px-8 py-3 rounded-md text-lg font-medium transition-colors">
               Schedule Demo with Comparisons
             </button>
           </div>
        </div>
      </div>
    </section>
  );
}
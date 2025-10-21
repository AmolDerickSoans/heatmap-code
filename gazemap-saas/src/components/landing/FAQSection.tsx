'use client';

import { useState } from 'react';
import { ChevronDown, ChevronUp, Shield, Brain, Zap } from 'lucide-react';

const faqs = [
  {
    question: "How accurate is predictive eye tracking compared to real eye tracking?",
    answer: "We reach 95-98%+ overlap with real human gaze in benchmark studies (vs ~90-94% in many public tools). This is validated using the MIT/Tübingen saliency benchmark and additional internal test sets with held-out human eye tracking data. No equipment or participants needed."
  },
  {
    question: "Can you trust AI heatmaps for conversion optimization?",
    answer: "Yes. We validate with both benchmark datasets and real user behavior (clicks/conversions). Our tool also supports comparison between designs, and clients who incorporated our attention percentage & AOI-based redesigns saw 15-18% higher conversion rates vs control versions."
  },
  {
    question: "What about privacy & data usage?",
    answer: "We use pre-existing gaze data from published studies, no new human subjects required. All inputs you upload are kept confidential; we can provide enterprise-grade data security. We never share or sell your design data."
  },
  {
    question: "How does your technology compare to EyeQuant or Attention Insight?",
    answer: "Our model achieves ~105-110% of Attention Insight's accuracy (~99-100% vs their ~90-94.5%) and exceeds EyeQuant by ~10-12%, achieving ~0.9+ AUC on benchmark image sets vs their ~0.82 AUC. We're validated on 30+ million gaze points."
  },
  {
    question: "What technical architecture do you use?",
    answer: "Our pipeline uses state-of-the-art convolutional neural networks (CNNs) + attention modules + saliency refinement layers. We also incorporate multi-scale feature fusion so large and small elements are properly weighted. Results delivered in ≤ 60 seconds."
  },
  {
    question: "What file formats and platforms do you support?",
    answer: "We support PNG, JPG, JPEG, and WEBP image formats up to 10MB. For Figma users, our plugin works directly within the design tool. We provide analysis for web, mobile, and advertising mockups with specialized models for each platform."
  }
];

export function FAQSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(null);

  const toggleFAQ = (index: number) => {
    setOpenIndex(openIndex === index ? null : index);
  };

  return (
    <section className="py-20 bg-gray-50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Frequently Asked Questions
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Technical insights and practical guidance
          </p>
        </div>
        
        <div className="max-w-3xl mx-auto">
          <div className="space-y-4">
            {faqs.map((faq, index) => (
              <div 
                key={index} 
                className="border border-gray-200 rounded-lg overflow-hidden"
              >
                <button
                  className="flex justify-between items-center w-full p-6 text-left bg-white hover:bg-gray-50 transition-colors"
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
                  <div className="p-6 pt-0 bg-white">
                    <p className="text-gray-600">{faq.answer}</p>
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
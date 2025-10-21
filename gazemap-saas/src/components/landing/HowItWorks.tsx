import { 
  Database, 
  Cpu, 
  BarChart3,
  Zap
} from 'lucide-react';

const steps = [
  {
    title: "Data Collection & Model Training",
    description: "We aggregate over 30 million gaze points/fixations from multiple eye tracking studies across demographics, devices, lighting, and image types. These form the training and validation sets.",
    icon: Database,
  },
  {
    title: "Deep Learning Architecture",
    description: "Our pipeline uses state-of-the-art convolutional neural networks (CNNs) + attention modules + saliency refinement layers. We also incorporate multi-scale feature fusion so large and small elements are properly weighted.",
    icon: Cpu,
  },
  {
    title: "Benchmarking & Validation",
    description: "Validated on MIT Saliency Benchmark & similar datasets. Cross-comparison with baselines: real eye tracking, Attention Insight, EyeQuant, Feng-GUI etc. Real-world testing shows 10-20% conversion lift.",
    icon: BarChart3,
  },
  {
    title: "Performance & Speed",
    description: "Results delivered in seconds (≤ 60s for full-page heatmaps) with web, mobile, ad mockups. Lightweight infrastructure ensures minimal delay for fast-moving design/marketing cycles.",
    icon: Zap,
  },
];

export function HowItWorks() {
  return (
    <section className="py-20">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            How Our Technology Works
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Technical transparency in our predictive attention analytics pipeline
          </p>
        </div>
        
        <div className="relative">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {steps.map((step, index) => (
              <div key={index} className="text-center relative">
                <div className="relative z-10 mb-6">
                  <div className="w-20 h-20 rounded-full bg-blue-100 flex items-center justify-center mx-auto mb-4 border-4 border-white shadow-lg">
                    <step.icon className="h-10 w-10 text-blue-600" />
                  </div>
                </div>
                <h3 className="text-xl font-semibold text-foreground mb-2">{step.title}</h3>
                <p className="text-gray-600">{step.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
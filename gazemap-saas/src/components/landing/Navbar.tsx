'use client';

import { useState } from 'react';
import Link from 'next/link';
import { Menu, MenuItem, ProductItem } from '@/components/ui/navbar-menu';
import { cn } from '@/lib/utils';

export function Navbar() {
  const [active, setActive] = useState<string | null>(null);

  return (
    <header className="sticky top-0 z-50 w-full border-b border-gray-200 bg-white/80 backdrop-blur-sm">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          <div className="flex items-center">
            <Link href="/" className="flex-shrink-0 font-bold text-xl text-foreground">
              GazeMap
            </Link>
          </div>
          
          <div className="hidden md:block">
            <Menu setActive={setActive}>
              <MenuItem setActive={setActive} active={active} item="Solutions">
                <div className="flex space-x-4">
                  <ProductItem
                    title="Design Teams"
                    description="Predict user attention for your UI designs before user testing"
                    href="/solutions/design"
                    src="https://assets.aceternity.com/demos/Screenshot+2024-02-28+at+11.45.17 PM.png"
                  />
                  <ProductItem
                    title="Product Managers"
                    description="Validate product decisions with predictive attention data"
                    href="/solutions/product"
                    src="https://assets.aceternity.com/demos/Screenshot+2024-02-29+at+12.06.36 AM.png"
                  />
                </div>
              </MenuItem>
              <MenuItem setActive={setActive} active={active} item="Resources">
                <div className="flex space-x-4">
                  <ProductItem
                    title="Documentation"
                    description="Comprehensive guides and API references"
                    href="/docs"
                    src="https://assets.aceternity.com/demos/Screenshot+2024-02-29+at+12.06.36 AM.png"
                  />
                  <ProductItem
                    title="Blog"
                    description="Insights on attention prediction and UX research"
                    href="/blog"
                    src="https://assets.aceternity.com/demos/Screenshot+2024-02-28+at+11.45.17 PM.png"
                  />
                </div>
              </MenuItem>
              <MenuItem setActive={setActive} active={active} item="Pricing">
                <div className="p-4">
                  <h3 className="text-lg font-bold mb-2">Pricing Plans</h3>
                  <p className="text-sm text-gray-600">Choose the plan that fits your needs</p>
                </div>
              </MenuItem>
              <MenuItem setActive={setActive} active={active} item="Demo">
                <div className="p-4">
                  <Link href="/demo" className="text-blue-600 hover:underline">
                    View Aceternity UI Demo
                  </Link>
                </div>
              </MenuItem>
            </Menu>
          </div>
          
           <div className="flex items-center space-x-4">
             <Link
               href="/dashboard"
               className="text-sm font-medium text-foreground hover:text-blue-600 transition-colors"
             >
               Sign in
             </Link>
             <Link
               href="/dashboard"
               className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
             >
               Get Started
             </Link>
           </div>
        </div>
      </div>
    </header>
  );
}
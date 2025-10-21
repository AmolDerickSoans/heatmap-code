'use client'

import { useState, useEffect } from 'react'
import { useSession, signOut } from 'next-auth/react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Plus, LogOut } from 'lucide-react'
import Link from 'next/link'
import { UploadZone } from '@/components/dashboard/UploadZone'
import { Canvas } from '@/components/canvas/Canvas'
import { AnalysisResults } from '@/components/dashboard/AnalysisResults'
import { AnalysisData } from '@/types/analysis'

export default function DashboardPage() {
  const { data: session, status } = useSession()
  const router = useRouter()
  const [analysisId, setAnalysisId] = useState<string | null>(null)
  const [analysisData, setAnalysisData] = useState<AnalysisData | null>(null)

  useEffect(() => {
    if (status === 'unauthenticated') {
      router.push('/auth/signin')
    }
  }, [status, router])

  // Poll for analysis results
  useEffect(() => {
    if (!analysisId) return

    let pollingInterval: NodeJS.Timeout
    let attempts = 0
    const maxAttempts = 30 // 30 attempts = ~2.5 minutes at 5s intervals

    const pollAnalysis = async () => {
      try {
        const result = await getAnalysis(analysisId)

        if (result.status === 'completed' && result.result) {
          setAnalysisData(result.result)
          clearInterval(pollingInterval)
        } else if (result.status === 'failed') {
          console.error('Analysis failed:', result.error)
          clearInterval(pollingInterval)
        } else if (attempts >= maxAttempts) {
          console.error('Analysis polling timed out')
          clearInterval(pollingInterval)
        }

        attempts++
      } catch (error) {
        console.error('Error polling analysis:', error)
        attempts++
        if (attempts >= maxAttempts) {
          clearInterval(pollingInterval)
        }
      }
    }

    // Start polling immediately, then every 5 seconds
    pollAnalysis()
    pollingInterval = setInterval(pollAnalysis, 5000)

    return () => {
      if (pollingInterval) {
        clearInterval(pollingInterval)
      }
    }
  }, [analysisId])

  if (status === 'loading') {
    return <div className="min-h-screen flex items-center justify-center">Loading...</div>
  }

  if (status === 'unauthenticated') {
    return null
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-transparent">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-foreground">Welcome back, {session?.user?.name}</h1>
              <p className="text-muted-foreground">Ready to analyze a new design?</p>
            </div>
            <div className="flex items-center gap-4">
              <Button asChild>
                <Link href="/projects/new">
                  <Plus className="w-4 h-4 mr-2" />
                  New Project
                </Link>
              </Button>
              <Button variant="outline" onClick={() => signOut()}>
                <LogOut className="w-4 h-4 mr-2" />
                Sign Out
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div>
            <UploadZone onAnalysisCreated={setAnalysisId} />
          </div>
          
           <div className="space-y-4">
             {analysisData ? (
               <>
                 <div className="h-96 border rounded-lg overflow-hidden">
                   <Canvas
                     imageUrl={analysisData.heatmap_url} // This should be the original image URL, but for now using heatmap
                     analysisData={analysisData}
                     className="w-full h-full"
                   />
                 </div>
                 <AnalysisResults data={analysisData} />
               </>
             ) : (
               <div className="flex items-center justify-center h-96 border-2 border-dashed rounded-lg">
                 <p className="text-muted-foreground">Your analysis will appear here.</p>
               </div>
             )}
           </div>
        </div>
      </main>
    </div>
  )
}
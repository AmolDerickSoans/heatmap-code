import { NextResponse } from 'next/server'

export async function GET(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id: projectId } = await params

  // TODO: Fetch project data from the database
  const project = {
    id: projectId,
    name: `Project ${projectId}`,
    description: 'This is a mock project description.',
  }

  return NextResponse.json(project)
}

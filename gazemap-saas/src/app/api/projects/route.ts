import { NextResponse } from 'next/server'
import { authOptions } from '@/app/api/auth/[...nextauth]/route'
import { getServerSession } from 'next-auth/next'

export async function POST(request: Request) {
  const session = await getServerSession(authOptions)

  if (!session) {
    return new NextResponse('Unauthorized', { status: 401 })
  }

  const { projectName, projectDescription } = await request.json()

  // TODO: Save the project to the database
  console.log('New project created:', { projectName, projectDescription })

  return NextResponse.json({ message: 'Project created successfully' })
}

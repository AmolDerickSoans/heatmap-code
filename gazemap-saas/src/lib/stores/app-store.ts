import { create } from 'zustand'
import { devtools, persist } from 'zustand/middleware'
import type { AppState, User, Project, DesignVersion, CanvasState, TimelineEvent, CollaborationSession } from '@/types'

interface AppStore extends AppState {
  // User actions
  setUser: (user: User | null) => void
  updateUser: (updates: Partial<User>) => void

  // Project actions
  setCurrentProject: (project: Project | null) => void
  updateProject: (updates: Partial<Project>) => void
  addVersion: (version: DesignVersion) => void
  updateVersion: (versionId: string, updates: Partial<DesignVersion>) => void
  setProjects: (projects: Project[]) => void
  addProject: (project: Project) => void
  removeProject: (projectId: string) => void

  // Version actions
  setCurrentVersion: (version: DesignVersion | null) => void

  // Canvas actions
  updateCanvas: (updates: Partial<CanvasState>) => void
  setCanvasTool: (tool: CanvasState['tool']) => void
  setZoom: (zoom: number) => void
  setPan: (x: number, y: number) => void

  // Timeline actions
  addTimelineEvent: (event: TimelineEvent) => void
  setTimelineLoading: (loading: boolean) => void

  // Collaboration actions
  setCollaborationSession: (session: CollaborationSession | null) => void
  updateParticipantCursor: (userId: string, cursor: { x: number; y: number }) => void

  // UI actions
  setSidebarOpen: (open: boolean) => void
  setPanelOpen: (open: boolean) => void
  setTheme: (theme: 'light' | 'dark') => void

  // Reset actions
  reset: () => void
}

const initialState: AppState = {
  user: null,
  projects: null,
  currentProject: null,
  currentVersion: null,
  canvas: {
    zoom: 1,
    panX: 0,
    panY: 0,
    selectedElements: [],
    tool: 'select',
    heatmapOpacity: 0.7,
    showElements: true,
    showFocalPoints: true,
    showScanPath: false,
  },
  timeline: {
    events: [],
    isLoading: false,
  },
  collaboration: null,
  ui: {
    sidebarOpen: true,
    panelOpen: true,
    theme: 'dark',
  },
}

export const useAppStore = create<AppStore>()(
  devtools(
    persist(
      (set, get) => ({
        ...initialState,

        // User actions
        setUser: (user) => set({ user }),
        updateUser: (updates) => set((state) => ({
          user: state.user ? { ...state.user, ...updates } : null
        })),

        // Project actions
        setCurrentProject: (project) => set({ currentProject: project }),
        updateProject: (updates) => set((state) => ({
          currentProject: state.currentProject ? { ...state.currentProject, ...updates } : null
        })),
        addVersion: (version) => set((state) => ({
          currentProject: state.currentProject ? {
            ...state.currentProject,
            versions: [...state.currentProject.versions, version],
            version_count: state.currentProject.version_count + 1
          } : null
        })),
        updateVersion: (versionId, updates) => set((state) => ({
          currentProject: state.currentProject ? {
            ...state.currentProject,
            versions: state.currentProject.versions.map(v =>
              v.id === versionId ? { ...v, ...updates } : v
            )
          } : null,
          currentVersion: state.currentVersion?.id === versionId
            ? { ...state.currentVersion, ...updates }
            : state.currentVersion
        })),
        setProjects: (projects) => set({ projects }),
        addProject: (project) => set((state) => ({
          projects: [...(state.projects || []), project]
        })),
        removeProject: (projectId) => set((state) => ({
          projects: (state.projects || []).filter(p => p.id !== projectId),
          currentProject: state.currentProject?.id === projectId ? null : state.currentProject
        })),

        // Version actions
        setCurrentVersion: (version) => set({ currentVersion: version }),

        // Canvas actions
        updateCanvas: (updates) => set((state) => ({
          canvas: { ...state.canvas, ...updates }
        })),
        setCanvasTool: (tool) => set((state) => ({
          canvas: { ...state.canvas, tool }
        })),
        setZoom: (zoom) => set((state) => ({
          canvas: { ...state.canvas, zoom }
        })),
        setPan: (x, y) => set((state) => ({
          canvas: { ...state.canvas, panX: x, panY: y }
        })),

        // Timeline actions
        addTimelineEvent: (event) => set((state) => ({
          timeline: {
            ...state.timeline,
            events: [event, ...state.timeline.events]
          }
        })),
        setTimelineLoading: (isLoading) => set((state) => ({
          timeline: { ...state.timeline, isLoading }
        })),

        // Collaboration actions
        setCollaborationSession: (session) => set({ collaboration: session }),
        updateParticipantCursor: (userId, cursor) => set((state) => ({
          collaboration: state.collaboration ? {
            ...state.collaboration,
            cursors: {
              ...state.collaboration.cursors,
              [userId]: { ...cursor, timestamp: new Date() }
            }
          } : null
        })),

        // UI actions
        setSidebarOpen: (open) => set((state) => ({
          ui: { ...state.ui, sidebarOpen: open }
        })),
        setPanelOpen: (open) => set((state) => ({
          ui: { ...state.ui, panelOpen: open }
        })),
        setTheme: (theme) => set((state) => ({
          ui: { ...state.ui, theme }
        })),

        // Reset actions
        reset: () => set(initialState),
      }),
      {
        name: 'gazemap-storage',
        partialize: (state) => ({
          ui: state.ui,
          // Don't persist sensitive data like user session
        }),
      }
    ),
    {
      name: 'app-store',
    }
  )
)
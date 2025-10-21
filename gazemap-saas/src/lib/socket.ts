import { io, Socket } from 'socket.io-client';

export interface CommentData {
  id: string;
  user_id: string;
  text: string;
  x: number;
  y: number;
  created_at: string;
  version_id: string;
  project_id: string;
  is_resolved: boolean;
}

export interface CursorData {
  user_id: string;
  x: number;
  y: number;
}

export interface UserPresenceData {
  user_id: string;
  sid: string;
}

class SocketManager {
  private socket: Socket | null = null;
  private currentProjectId: string | null = null;

  connect(): Socket {
    if (this.socket?.connected) {
      return this.socket;
    }

    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

    this.socket = io(backendUrl, {
      transports: ['websocket', 'polling'],
      upgrade: true,
    });

    this.setupEventListeners();

    return this.socket;
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      this.currentProjectId = null;
    }
  }

  joinProject(projectId: string, userId: string): void {
    if (!this.socket) {
      this.connect();
    }

    this.currentProjectId = projectId;
    this.socket!.emit('join_project', {
      project_id: projectId,
      user_id: userId,
    });
  }

  leaveProject(projectId: string, userId: string): void {
    if (this.socket && this.currentProjectId === projectId) {
      this.socket.emit('leave_project', {
        project_id: projectId,
        user_id: userId,
      });
      this.currentProjectId = null;
    }
  }

  updateCursor(x: number, y: number, userId: string): void {
    if (this.socket && this.currentProjectId) {
      this.socket.emit('cursor_move', {
        project_id: this.currentProjectId,
        user_id: userId,
        x,
        y,
      });
    }
  }

  addComment(commentData: Omit<CommentData, 'id' | 'created_at'>): void {
    if (this.socket && this.currentProjectId) {
      this.socket.emit('add_comment', commentData);
    }
  }

  updateComment(commentId: string, text: string, userId: string): void {
    if (this.socket && this.currentProjectId) {
      this.socket.emit('update_comment', {
        project_id: this.currentProjectId,
        comment_id: commentId,
        user_id: userId,
        text,
      });
    }
  }

  deleteComment(commentId: string, userId: string): void {
    if (this.socket && this.currentProjectId) {
      this.socket.emit('delete_comment', {
        project_id: this.currentProjectId,
        comment_id: commentId,
        user_id: userId,
      });
    }
  }

  // Event listener setup
  private setupEventListeners(): void {
    if (!this.socket) return;

    this.socket.on('connected', (data) => {
      console.log('Connected to collaboration server:', data.sid);
    });

    this.socket.on('user_joined', (data: UserPresenceData) => {
      console.log('User joined:', data.user_id);
      // Dispatch custom event for React components
      window.dispatchEvent(new CustomEvent('userJoined', { detail: data }));
    });

    this.socket.on('user_left', (data: UserPresenceData) => {
      console.log('User left:', data.user_id);
      window.dispatchEvent(new CustomEvent('userLeft', { detail: data }));
    });

    this.socket.on('cursor_update', (data: CursorData) => {
      window.dispatchEvent(new CustomEvent('cursorUpdate', { detail: data }));
    });

    this.socket.on('comment_added', (data: CommentData) => {
      window.dispatchEvent(new CustomEvent('commentAdded', { detail: data }));
    });

    this.socket.on('comment_updated', (data: CommentData) => {
      window.dispatchEvent(new CustomEvent('commentUpdated', { detail: data }));
    });

    this.socket.on('comment_deleted', (data: { id: string; user_id: string }) => {
      window.dispatchEvent(new CustomEvent('commentDeleted', { detail: data }));
    });

    this.socket.on('connect_error', (error) => {
      console.error('Socket connection error:', error);
    });

    this.socket.on('disconnect', (reason) => {
      console.log('Socket disconnected:', reason);
    });
  }

  // Get current connection status
  get isConnected(): boolean {
    return this.socket?.connected || false;
  }

  // Get current project ID
  get currentProject(): string | null {
    return this.currentProjectId;
  }
}

// Export singleton instance
export const socketManager = new SocketManager();

// Export types
export type { Socket };
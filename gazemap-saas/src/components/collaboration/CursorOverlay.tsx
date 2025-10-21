'use client';

import React, { useEffect, useState } from 'react';
import { socketManager, CursorData } from '@/lib/socket';

interface Cursor {
  user_id: string;
  x: number;
  y: number;
  name?: string;
  color?: string;
}

interface CursorOverlayProps {
  projectId: string;
  currentUserId: string;
  containerRef: React.RefObject<HTMLElement>;
  className?: string;
}

export const CursorOverlay: React.FC<CursorOverlayProps> = ({
  projectId,
  currentUserId,
  containerRef,
  className = '',
}) => {
  const [cursors, setCursors] = useState<Map<string, Cursor>>(new Map());

  // Generate consistent colors for users
  const getUserColor = (userId: string): string => {
    const colors = [
      '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
      '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9'
    ];
    let hash = 0;
    for (let i = 0; i < userId.length; i++) {
      hash = userId.charCodeAt(i) + ((hash << 5) - hash);
    }
    return colors[Math.abs(hash) % colors.length];
  };

  useEffect(() => {
    const handleCursorUpdate = (event: CustomEvent<CursorData>) => {
      const cursorData = event.detail;

      // Don't show our own cursor
      if (cursorData.user_id === currentUserId) return;

      setCursors(prev => {
        const newCursors = new Map(prev);
        newCursors.set(cursorData.user_id, {
          user_id: cursorData.user_id,
          x: cursorData.x,
          y: cursorData.y,
          name: `User ${cursorData.user_id.slice(0, 8)}`,
          color: getUserColor(cursorData.user_id),
        });
        return newCursors;
      });

      // Remove cursor after 5 seconds of inactivity
      setTimeout(() => {
        setCursors(prev => {
          const newCursors = new Map(prev);
          newCursors.delete(cursorData.user_id);
          return newCursors;
        });
      }, 5000);
    };

    // Listen for cursor updates
    window.addEventListener('cursorUpdate', handleCursorUpdate as EventListener);

    // Track mouse movement and send cursor updates
    const handleMouseMove = (event: MouseEvent) => {
      if (!containerRef.current) return;

      const rect = containerRef.current.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;

      // Only send updates if within container bounds
      if (x >= 0 && x <= rect.width && y >= 0 && y <= rect.height) {
        socketManager.updateCursor(x, y, currentUserId);
      }
    };

    const container = containerRef.current;
    if (container) {
      container.addEventListener('mousemove', handleMouseMove);
    }

    // Cleanup
    return () => {
      window.removeEventListener('cursorUpdate', handleCursorUpdate as EventListener);
      if (container) {
        container.removeEventListener('mousemove', handleMouseMove);
      }
    };
  }, [projectId, currentUserId, containerRef]);

  if (cursors.size === 0) {
    return null;
  }

  return (
    <div className={`absolute inset-0 pointer-events-none z-50 ${className}`}>
      {Array.from(cursors.values()).map((cursor) => (
        <div
          key={cursor.user_id}
          className="absolute transition-all duration-100 ease-out"
          style={{
            left: cursor.x,
            top: cursor.y,
            transform: 'translate(-2px, -2px)',
          }}
        >
          {/* Cursor pointer */}
          <svg
            width="20"
            height="20"
            viewBox="0 0 20 20"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            className="drop-shadow-lg"
          >
            <path
              d="M2 2L12 12L8 16L10 18L18 10L16 8L12 12L2 2Z"
              fill={cursor.color}
              stroke="white"
              strokeWidth="1"
            />
          </svg>

          {/* User name label */}
          <div
            className="absolute top-5 left-2 px-2 py-1 rounded text-xs font-medium text-white whitespace-nowrap shadow-lg"
            style={{ backgroundColor: cursor.color }}
          >
            {cursor.name}
          </div>
        </div>
      ))}
    </div>
  );
};
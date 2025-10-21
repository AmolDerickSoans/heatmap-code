'use client';

import React, { useEffect, useState } from 'react';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { socketManager, UserPresenceData } from '@/lib/socket';

interface UserPresence {
  user_id: string;
  sid: string;
  name?: string;
  avatar?: string;
  isOnline: boolean;
}

interface PresenceIndicatorProps {
  projectId: string;
  currentUserId: string;
  className?: string;
}

export const PresenceIndicator: React.FC<PresenceIndicatorProps> = ({
  projectId,
  currentUserId,
  className = '',
}) => {
  const [onlineUsers, setOnlineUsers] = useState<UserPresence[]>([]);

  useEffect(() => {
    // Join the project collaboration session
    socketManager.joinProject(projectId, currentUserId);

    // Listen for user presence events
    const handleUserJoined = (event: CustomEvent<UserPresenceData>) => {
      const userData = event.detail;
      setOnlineUsers(prev => {
        // Remove any existing entry for this user
        const filtered = prev.filter(u => u.user_id !== userData.user_id);
        // Add the new user
        return [...filtered, {
          user_id: userData.user_id,
          sid: userData.sid,
          name: `User ${userData.user_id.slice(0, 8)}`, // Mock name
          isOnline: true,
        }];
      });
    };

    const handleUserLeft = (event: CustomEvent<UserPresenceData>) => {
      const userData = event.detail;
      setOnlineUsers(prev => prev.filter(u => u.user_id !== userData.user_id));
    };

    // Add event listeners
    window.addEventListener('userJoined', handleUserJoined as EventListener);
    window.addEventListener('userLeft', handleUserLeft as EventListener);

    // Cleanup on unmount
    return () => {
      socketManager.leaveProject(projectId, currentUserId);
      window.removeEventListener('userJoined', handleUserJoined as EventListener);
      window.removeEventListener('userLeft', handleUserLeft as EventListener);
    };
  }, [projectId, currentUserId]);

  // Filter out current user and limit to 5 users for display
  const displayUsers = onlineUsers
    .filter(user => user.user_id !== currentUserId)
    .slice(0, 5);

  const additionalCount = Math.max(0, onlineUsers.length - displayUsers.length - 1); // -1 for current user

  if (displayUsers.length === 0) {
    return (
      <div className={`flex items-center space-x-2 ${className}`}>
        <Badge variant="secondary" className="text-xs">
          Only you online
        </Badge>
      </div>
    );
  }

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <div className="flex -space-x-2">
        {displayUsers.map((user) => (
          <Avatar key={user.user_id} className="w-6 h-6 border-2 border-background">
            <AvatarImage src={user.avatar} alt={user.name} />
            <AvatarFallback className="text-xs">
              {user.name?.charAt(0).toUpperCase() || 'U'}
            </AvatarFallback>
          </Avatar>
        ))}
      </div>

      <div className="flex items-center space-x-1">
        <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
        <span className="text-xs text-muted-foreground">
          {displayUsers.length} online
          {additionalCount > 0 && ` +${additionalCount} more`}
        </span>
      </div>
    </div>
  );
};
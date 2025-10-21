'use client';

import React, { useEffect, useState, useRef } from 'react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { socketManager, CommentData } from '@/lib/socket';
import { MessageCircle, X, Send, Reply } from 'lucide-react';

interface Comment {
  id: string;
  user_id: string;
  text: string;
  x: number;
  y: number;
  created_at: string;
  version_id: string;
  project_id: string;
  is_resolved: boolean;
  replies?: Comment[];
  updated_at?: string;
}

interface CommentThreadProps {
  projectId: string;
  versionId: string;
  currentUserId: string;
  containerRef: React.RefObject<HTMLElement>;
  className?: string;
}

export const CommentThread: React.FC<CommentThreadProps> = ({
  projectId,
  versionId,
  currentUserId,
  containerRef,
  className = '',
}) => {
  const [comments, setComments] = useState<Comment[]>([]);
  const [selectedComment, setSelectedComment] = useState<Comment | null>(null);
  const [newCommentText, setNewCommentText] = useState('');
  const [isAddingComment, setIsAddingComment] = useState(false);
  const [commentPosition, setCommentPosition] = useState<{ x: number; y: number } | null>(null);
  const [editingComment, setEditingComment] = useState<Comment | null>(null);
  const [editText, setEditText] = useState('');

  useEffect(() => {
    const handleCommentAdded = (event: CustomEvent<CommentData>) => {
      const commentData = event.detail;
      const newComment: Comment = {
        ...commentData,
        replies: [],
      };
      setComments(prev => [...prev, newComment]);
    };

    const handleCommentUpdated = (event: CustomEvent<CommentData>) => {
      const updatedComment = event.detail;
      setComments(prev =>
        prev.map(comment =>
          comment.id === updatedComment.id
            ? { ...comment, ...updatedComment }
            : comment
        )
      );
    };

    const handleCommentDeleted = (event: CustomEvent<{ id: string; user_id: string }>) => {
      const deletedComment = event.detail;
      setComments(prev => prev.filter(comment => comment.id !== deletedComment.id));
    };

    // Listen for comment events
    window.addEventListener('commentAdded', handleCommentAdded as EventListener);
    window.addEventListener('commentUpdated', handleCommentUpdated as EventListener);
    window.addEventListener('commentDeleted', handleCommentDeleted as EventListener);

    // Handle clicks on the container to add comments
    const handleContainerClick = (event: MouseEvent) => {
      if (!containerRef.current || isAddingComment) return;

      const rect = containerRef.current.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;

      // Only allow comments within container bounds
      if (x >= 0 && x <= rect.width && y >= 0 && y <= rect.height) {
        setCommentPosition({ x, y });
        setIsAddingComment(true);
      }
    };

    const container = containerRef.current;
    if (container) {
      container.addEventListener('click', handleContainerClick);
    }

    // Cleanup
    return () => {
      window.removeEventListener('commentAdded', handleCommentAdded as EventListener);
      window.removeEventListener('commentUpdated', handleCommentUpdated as EventListener);
      window.removeEventListener('commentDeleted', handleCommentDeleted as EventListener);
      if (container) {
        container.removeEventListener('click', handleContainerClick);
      }
    };
  }, [projectId, versionId, currentUserId, containerRef, isAddingComment]);

  const handleAddComment = () => {
    if (!newCommentText.trim() || !commentPosition) return;

    socketManager.addComment({
      project_id: projectId,
      version_id: versionId,
      user_id: currentUserId,
      text: newCommentText.trim(),
      x: commentPosition.x,
      y: commentPosition.y,
    });

    setNewCommentText('');
    setIsAddingComment(false);
    setCommentPosition(null);
  };

  const handleCancelComment = () => {
    setNewCommentText('');
    setIsAddingComment(false);
    setCommentPosition(null);
  };

  const handleEditComment = (comment: Comment) => {
    setEditingComment(comment);
    setEditText(comment.text);
  };

  const handleSaveEdit = () => {
    if (!editingComment || !editText.trim()) return;

    socketManager.updateComment(editingComment.id, editText.trim(), currentUserId);
    setEditingComment(null);
    setEditText('');
  };

  const handleCancelEdit = () => {
    setEditingComment(null);
    setEditText('');
  };

  const handleDeleteComment = (commentId: string) => {
    if (confirm('Are you sure you want to delete this comment?')) {
      socketManager.deleteComment(commentId, currentUserId);
    }
  };

  const handleToggleResolved = (comment: Comment) => {
    // For now, we'll update the comment text to mark as resolved
    const newText = comment.is_resolved
      ? comment.text.replace('[RESOLVED] ', '')
      : `[RESOLVED] ${comment.text}`;

    socketManager.updateComment(comment.id, newText, currentUserId);
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleString();
  };

  return (
    <div className={`relative ${className}`}>
      {/* Comment markers on the design */}
      {comments.map((comment) => (
        <div
          key={comment.id}
          className="absolute cursor-pointer group"
          style={{
            left: comment.x - 12,
            top: comment.y - 12,
          }}
          onClick={() => setSelectedComment(comment)}
        >
          <div className="w-6 h-6 bg-blue-500 rounded-full flex items-center justify-center shadow-lg group-hover:bg-blue-600 transition-colors">
            <MessageCircle className="w-3 h-3 text-white" />
          </div>
        </div>
      ))}

      {/* New comment marker */}
      {isAddingComment && commentPosition && (
        <div
          className="absolute"
          style={{
            left: commentPosition.x - 12,
            top: commentPosition.y - 12,
          }}
        >
          <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center shadow-lg animate-pulse">
            <MessageCircle className="w-3 h-3 text-white" />
          </div>
        </div>
      )}

      {/* Comment popup */}
      {selectedComment && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4 max-h-[80vh] overflow-hidden">
            <div className="p-4 border-b">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold">Comments</h3>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setSelectedComment(null)}
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
            </div>

            <div className="p-4 max-h-96 overflow-y-auto">
              <div className="space-y-4">
                {/* Main comment */}
                <div className="flex space-x-3">
                  <Avatar className="w-8 h-8">
                    <AvatarFallback>
                      {selectedComment.user_id.slice(0, 2).toUpperCase()}
                    </AvatarFallback>
                  </Avatar>
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <span className="font-medium text-sm">
                          User {selectedComment.user_id.slice(0, 8)}
                        </span>
                        <span className="text-xs text-gray-500">
                          {formatTimestamp(selectedComment.created_at)}
                        </span>
                        {selectedComment.is_resolved && (
                          <span className="px-2 py-1 text-xs bg-green-100 text-green-800 rounded">
                            Resolved
                          </span>
                        )}
                      </div>
                      {selectedComment.user_id === currentUserId && (
                        <div className="flex space-x-1">
                          <button
                            onClick={() => handleEditComment(selectedComment)}
                            className="text-xs text-blue-600 hover:text-blue-800"
                          >
                            Edit
                          </button>
                          <button
                            onClick={() => handleToggleResolved(selectedComment)}
                            className="text-xs text-green-600 hover:text-green-800"
                          >
                            {selectedComment.is_resolved ? 'Unresolve' : 'Resolve'}
                          </button>
                          <button
                            onClick={() => handleDeleteComment(selectedComment.id)}
                            className="text-xs text-red-600 hover:text-red-800"
                          >
                            Delete
                          </button>
                        </div>
                      )}
                    </div>

                    {editingComment?.id === selectedComment.id ? (
                      <div className="mt-2 space-y-2">
                        <textarea
                          value={editText}
                          onChange={(e) => setEditText(e.target.value)}
                          className="w-full p-2 border rounded text-sm"
                          rows={3}
                        />
                        <div className="flex space-x-2">
                          <button
                            onClick={handleSaveEdit}
                            className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700"
                          >
                            Save
                          </button>
                          <button
                            onClick={handleCancelEdit}
                            className="px-3 py-1 bg-gray-600 text-white rounded text-sm hover:bg-gray-700"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    ) : (
                      <p className={`text-sm mt-1 ${selectedComment.is_resolved ? 'line-through text-gray-500' : ''}`}>
                        {selectedComment.text}
                      </p>
                    )}
                  </div>
                </div>

                {/* Replies would go here */}
                {selectedComment.replies && selectedComment.replies.length > 0 && (
                  <div className="ml-8 space-y-3">
                    {selectedComment.replies.map((reply) => (
                      <div key={reply.id} className="flex space-x-3">
                        <Avatar className="w-6 h-6">
                          <AvatarFallback className="text-xs">
                            {reply.user_id.slice(0, 2).toUpperCase()}
                          </AvatarFallback>
                        </Avatar>
                        <div className="flex-1">
                          <div className="flex items-center space-x-2">
                            <span className="font-medium text-xs">
                              User {reply.user_id.slice(0, 8)}
                            </span>
                            <span className="text-xs text-gray-500">
                              {formatTimestamp(reply.created_at)}
                            </span>
                          </div>
                          <p className="text-xs mt-1">{reply.text}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add comment popup */}
      {isAddingComment && commentPosition && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
            <div className="p-4 border-b">
              <h3 className="text-lg font-semibold">Add Comment</h3>
            </div>

            <div className="p-4 space-y-4">
              <Textarea
                placeholder="Type your comment here..."
                value={newCommentText}
                onChange={(e) => setNewCommentText(e.target.value)}
                rows={3}
                autoFocus
              />

              <div className="flex justify-end space-x-2">
                <Button variant="outline" onClick={handleCancelComment}>
                  Cancel
                </Button>
                <Button onClick={handleAddComment} disabled={!newCommentText.trim()}>
                  <Send className="w-4 h-4 mr-2" />
                  Add Comment
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
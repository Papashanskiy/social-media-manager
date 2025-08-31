import React from 'react';
import { ExternalLink, Image, Video, Calendar } from 'lucide-react';
import { format } from 'date-fns';

function PublishedPosts({ data }) {
  if (!data.length) {
    return (
      <div className="card text-center py-12">
        <Image className="w-16 h-16 mx-auto mb-4 text-gray-400" />
        <h3 className="text-lg font-semibold mb-2">No Published Posts</h3>
        <p className="text-gray-400">
          Your published posts will appear here after you publish content.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="card-header">
        <h2 className="card-title">Published Posts</h2>
        <p className="card-subtitle">
          {data.length} post{data.length !== 1 ? 's' : ''} published to Instagram
        </p>
      </div>

      <div className="grid grid-3 gap-4">
        {data.map((post) => (
          <div key={post.id} className="card">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-2">
                {post.media_type === 'image' ? (
                  <Image className="w-4 h-4 text-accent-primary" />
                ) : (
                  <Video className="w-4 h-4 text-accent-primary" />
                )}
                <span className="text-sm font-medium">{post.media_type}</span>
              </div>
              
              {post.instagram_media_id && (
                <a
                  href={`https://www.instagram.com/p/${post.instagram_media_id}/`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-accent-primary hover:text-accent-secondary"
                >
                  <ExternalLink className="w-4 h-4" />
                </a>
              )}
            </div>

            <h4 className="font-medium mb-2 truncate">
              {post.original_filename}
            </h4>

            {post.caption && (
              <p className="text-sm text-gray-400 mb-3 line-clamp-3">
                {post.caption}
              </p>
            )}

            <div className="flex items-center gap-4 text-xs text-gray-500">
              <div className="flex items-center gap-1">
                <Calendar className="w-3 h-3" />
                <span>Published {format(new Date(post.published_at), 'MMM d, yyyy HH:mm')}</span>
              </div>
            </div>

            {post.scheduled_at && (
              <div className="mt-2 text-xs text-gray-500">
                Originally scheduled for {format(new Date(post.scheduled_at), 'MMM d, yyyy HH:mm')}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default PublishedPosts;

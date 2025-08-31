import React from 'react';
import { Activity, Upload, Send, Clock, AlertCircle, RefreshCw, Calendar } from 'lucide-react';
import { format } from 'date-fns';

const actionIcons = {
  upload: Upload,
  publish: Send,
  schedule: Clock,
  error: AlertCircle,
  retry: RefreshCw,
  login: Activity,
  scheduled_publish: Calendar,
  published: Send,
};

const actionColors = {
  upload: 'text-blue-400',
  publish: 'text-green-400',
  schedule: 'text-yellow-400',
  error: 'text-red-400',
  retry: 'text-orange-400',
  login: 'text-purple-400',
  scheduled_publish: 'text-indigo-400',
  published: 'text-green-400',
};

function ActivityLog({ data }) {
  if (!data.length) {
    return (
      <div className="card text-center py-12">
        <Activity className="w-16 h-16 mx-auto mb-4 text-gray-400" />
        <h3 className="text-lg font-semibold mb-2">No Activity</h3>
        <p className="text-gray-400">
          Your activity log will appear here as you use the platform.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="card-header">
        <h2 className="card-title">Activity Log</h2>
        <p className="card-subtitle">
          Timeline of your recent activities
        </p>
      </div>

      <div className="card">
        <div className="space-y-4">
          {data.map((activity, index) => {
            const IconComponent = actionIcons[activity.action] || Activity;
            const iconColor = actionColors[activity.action] || 'text-gray-400';
            const isLast = index === data.length - 1;

            return (
              <div key={activity.id} className="flex gap-4">
                {/* Timeline icon */}
                <div className="flex flex-col items-center">
                  <div className={`p-2 rounded-full bg-tertiary ${iconColor}`}>
                    <IconComponent className="w-4 h-4" />
                  </div>
                  {!isLast && (
                    <div className="w-px h-6 bg-border-color mt-2" />
                  )}
                </div>

                {/* Activity content */}
                <div className="flex-1 pb-4">
                  <div className="flex items-center justify-between mb-1">
                    <p className="font-medium">{activity.description}</p>
                    <span className="text-xs text-gray-500">
                      {format(new Date(activity.created_at), 'MMM d, HH:mm')}
                    </span>
                  </div>

                  {activity.media && (
                    <p className="text-sm text-gray-400">
                      File: {activity.media.original_filename} ({activity.media.media_type})
                    </p>
                  )}

                  {activity.metadata && (
                    <div className="mt-2 text-xs text-gray-500 bg-tertiary rounded p-2">
                      <pre>{JSON.stringify(activity.metadata, null, 2)}</pre>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default ActivityLog;

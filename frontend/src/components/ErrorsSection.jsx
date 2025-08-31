import React from 'react';
import { AlertCircle, RefreshCw, Calendar, FileX } from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { mediaAPI } from '../services/api';

function ErrorsSection({ data, onRetry }) {
  const handleRetry = async (jobId) => {
    try {
      await mediaAPI.retry(jobId);
      toast.success('Retry initiated successfully!');
      onRetry();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Retry failed');
    }
  };

  if (!data.length) {
    return (
      <div className="card text-center py-12">
        <AlertCircle className="w-16 h-16 mx-auto mb-4 text-gray-400" />
        <h3 className="text-lg font-semibold mb-2">No Errors</h3>
        <p className="text-gray-400">
          Great! You don't have any publishing errors.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="card-header">
        <h2 className="card-title">Publishing Errors</h2>
        <p className="card-subtitle">
          {data.length} error{data.length !== 1 ? 's' : ''} occurred during publishing
        </p>
      </div>

      <div className="space-y-3">
        {data.map((error) => (
          <div key={error.id} className="card border-l-4 border-l-error-color">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <AlertCircle className="w-4 h-4 text-error-color" />
                  <span className="font-medium">
                    {error.error_code ? `Error ${error.error_code}` : 'Publishing Error'}
                  </span>
                  <span className="text-xs text-gray-500">
                    {format(new Date(error.created_at), 'MMM d, yyyy HH:mm')}
                  </span>
                </div>

                <p className="text-sm text-gray-300 mb-3">
                  {error.error_message}
                </p>

                {error.media && (
                  <div className="flex items-center gap-2 text-xs text-gray-500">
                    <FileX className="w-3 h-3" />
                    <span>{error.media.original_filename}</span>
                    <span>({error.media.media_type})</span>
                  </div>
                )}

                {error.endpoint && (
                  <div className="mt-1 text-xs text-gray-600">
                    Endpoint: {error.endpoint}
                  </div>
                )}
              </div>

              {error.publish_job_id && (
                <button
                  onClick={() => handleRetry(error.publish_job_id)}
                  className="btn btn-secondary btn-small ml-4"
                >
                  <RefreshCw className="w-3 h-3" />
                  Retry
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ErrorsSection;

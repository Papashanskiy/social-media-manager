import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Calendar, Send, Image, Video, Clock } from 'lucide-react';
import toast from 'react-hot-toast';
import { mediaAPI } from '../services/api';

function UploadSection({ onSuccess }) {
  const [uploadedMedia, setUploadedMedia] = useState(null);
  const [caption, setCaption] = useState('');
  const [scheduledDate, setScheduledDate] = useState('');
  const [scheduledTime, setScheduledTime] = useState('');
  const [uploading, setUploading] = useState(false);
  const [publishing, setPublishing] = useState(false);

  const onDrop = async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('caption', caption);

      const response = await mediaAPI.upload(formData);
      setUploadedMedia(response.data);
      toast.success('Media uploaded successfully!');
      onSuccess();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png'],
      'video/*': ['.mp4', '.mov'],
    },
    maxFiles: 1,
    maxSize: 100 * 1024 * 1024, // 100MB
  });

  const handlePublish = async () => {
    if (!uploadedMedia) return;

    setPublishing(true);
    try {
      await mediaAPI.publish(uploadedMedia.id);
      toast.success('Media published successfully!');
      setUploadedMedia(null);
      setCaption('');
      onSuccess();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Publishing failed');
    } finally {
      setPublishing(false);
    }
  };

  const handleSchedule = async () => {
    if (!uploadedMedia || !scheduledDate || !scheduledTime) {
      toast.error('Please select date and time for scheduling');
      return;
    }

    const scheduledDateTime = new Date(`${scheduledDate}T${scheduledTime}`);
    
    setPublishing(true);
    try {
      await mediaAPI.schedule(uploadedMedia.id, scheduledDateTime.toISOString());
      toast.success('Media scheduled successfully!');
      setUploadedMedia(null);
      setCaption('');
      setScheduledDate('');
      setScheduledTime('');
      onSuccess();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Scheduling failed');
    } finally {
      setPublishing(false);
    }
  };

  const clearMedia = () => {
    setUploadedMedia(null);
    setCaption('');
  };

  return (
    <div className="space-y-6">
      {!uploadedMedia ? (
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Upload Media</h2>
            <p className="card-subtitle">
              Upload images or videos to publish on Instagram
            </p>
          </div>

          <div className="form-group">
            <label className="form-label">Caption (optional)</label>
            <textarea
              className="form-input form-textarea"
              placeholder="Write your caption here..."
              value={caption}
              onChange={(e) => setCaption(e.target.value)}
            />
          </div>

          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-accent-primary bg-accent-primary/10'
                : 'border-gray-600 hover:border-accent-primary/50'
            }`}
          >
            <input {...getInputProps()} />
            <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
            {uploading ? (
              <div className="flex items-center justify-center gap-2">
                <div className="loading-spinner" />
                <p>Uploading and processing...</p>
              </div>
            ) : isDragActive ? (
              <p className="text-accent-primary">Drop the file here...</p>
            ) : (
              <div>
                <p className="text-lg mb-2">
                  Drag & drop media here, or click to select
                </p>
                <p className="text-sm text-gray-400">
                  Supports JPG, PNG, MP4, MOV (max 100MB)
                </p>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Media Preview */}
          <div className="card">
            <div className="card-header">
              <h2 className="card-title">Media Preview</h2>
              <p className="card-subtitle">
                Review your media before publishing
              </p>
            </div>

            <div className="flex gap-6">
              <div className="flex-1">
                <div className="bg-tertiary rounded-lg p-4 mb-4">
                  <div className="flex items-center gap-3 mb-3">
                    {uploadedMedia.media_type === 'image' ? (
                      <Image className="w-5 h-5 text-accent-primary" />
                    ) : (
                      <Video className="w-5 h-5 text-accent-primary" />
                    )}
                    <span className="font-medium">{uploadedMedia.filename}</span>
                    <span className={`px-2 py-1 rounded text-xs ${
                      uploadedMedia.is_processed 
                        ? 'bg-green-500/20 text-green-400' 
                        : 'bg-yellow-500/20 text-yellow-400'
                    }`}>
                      {uploadedMedia.is_processed ? 'Processed' : 'Processing...'}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <span className="text-gray-400">Type:</span> {uploadedMedia.media_type}
                    </div>
                    <div>
                      <span className="text-gray-400">Size:</span> {(uploadedMedia.file_size / 1024 / 1024).toFixed(2)} MB
                    </div>
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label">Caption</label>
                  <textarea
                    className="form-input form-textarea"
                    placeholder="Write your caption here..."
                    value={caption}
                    onChange={(e) => setCaption(e.target.value)}
                  />
                </div>
              </div>
            </div>

            <div className="flex gap-3 pt-4">
              <button
                onClick={clearMedia}
                className="btn btn-secondary"
              >
                Upload New
              </button>
            </div>
          </div>

          {/* Publishing Options */}
          {uploadedMedia.is_processed && (
            <div className="grid grid-2 gap-6">
              {/* Publish Now */}
              <div className="card">
                <div className="card-header">
                  <h3 className="card-title">Publish Now</h3>
                  <p className="card-subtitle">
                    Publish immediately to Instagram
                  </p>
                </div>
                
                <button
                  onClick={handlePublish}
                  disabled={publishing}
                  className="btn btn-primary w-full"
                >
                  {publishing ? (
                    <>
                      <div className="loading-spinner" />
                      Publishing...
                    </>
                  ) : (
                    <>
                      <Send className="w-4 h-4" />
                      Publish Now
                    </>
                  )}
                </button>
              </div>

              {/* Schedule Publishing */}
              <div className="card">
                <div className="card-header">
                  <h3 className="card-title">Schedule Publishing</h3>
                  <p className="card-subtitle">
                    Schedule for later publishing
                  </p>
                </div>

                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="form-group">
                      <label className="form-label">Date</label>
                      <input
                        type="date"
                        className="form-input"
                        value={scheduledDate}
                        onChange={(e) => setScheduledDate(e.target.value)}
                        min={new Date().toISOString().split('T')[0]}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Time</label>
                      <input
                        type="time"
                        className="form-input"
                        value={scheduledTime}
                        onChange={(e) => setScheduledTime(e.target.value)}
                      />
                    </div>
                  </div>

                  <button
                    onClick={handleSchedule}
                    disabled={publishing || !scheduledDate || !scheduledTime}
                    className="btn btn-primary w-full"
                  >
                    {publishing ? (
                      <>
                        <div className="loading-spinner" />
                        Scheduling...
                      </>
                    ) : (
                      <>
                        <Clock className="w-4 h-4" />
                        Schedule Publishing
                      </>
                    )}
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default UploadSection;